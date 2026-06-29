from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
import time

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from bus_stop_reader.announcement import build_announcement
from bus_stop_reader.config import get_settings
from bus_stop_reader.db import create_schema, get_session, session_scope
from bus_stop_reader.demo_page import DEMO_HTML
from bus_stop_reader.models import (
    Announcement,
    ButtonPress,
    BusStop,
    Device,
    DeviceHealth,
    SystemError,
    UsageLog,
)
from bus_stop_reader.schemas import (
    AnnouncementRead,
    ButtonPressCreate,
    ButtonPressRead,
    ButtonPressResponse,
    BusStopRead,
    DeviceCreate,
    DeviceHealthCreate,
    DeviceHealthRead,
    DeviceRead,
    MetricsResponse,
    StopArrivalsResponse,
    UsageLogCreate,
    arrival_to_read,
)
from bus_stop_reader.simulator import generate_arrivals_for_stop, seed_reference_data


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    create_schema()
    with session_scope() as session:
        seed_reference_data(session)
    yield


app = FastAPI(
    title="Accessible Bus Stop Reader API",
    description="Simulated transport authority backend for a Raspberry Pi accessibility prototype.",
    version="0.2.0",
    lifespan=lifespan,
)


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    expected_key = get_settings().api_key
    if expected_key and x_api_key != expected_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "accessible-bus-stop-reader"}


@app.get("/demo", response_class=HTMLResponse)
def demo() -> str:
    return DEMO_HTML


@app.get("/bus-stops", response_model=list[BusStopRead], dependencies=[Depends(require_api_key)])
def list_bus_stops(session: Session = Depends(get_session)) -> list[BusStop]:
    statement = select(BusStop).where(BusStop.active.is_(True)).order_by(BusStop.stop_name.asc())
    return list(session.scalars(statement).all())


@app.post("/devices", response_model=DeviceRead, dependencies=[Depends(require_api_key)])
def upsert_device(payload: DeviceCreate, session: Session = Depends(get_session)) -> Device:
    if payload.stop_id and session.get(BusStop, payload.stop_id) is None:
        raise HTTPException(status_code=404, detail="Bus stop not found")

    device = session.get(Device, payload.device_id)
    if device is None:
        device = Device(**payload.model_dump())
        session.add(device)
    else:
        device.stop_id = payload.stop_id
        device.location_name = payload.location_name
        device.hardware_model = payload.hardware_model
    session.commit()
    session.refresh(device)
    return device


@app.get("/stops/{stop_id}/arrivals", response_model=StopArrivalsResponse, dependencies=[Depends(require_api_key)])
def get_arrivals(stop_id: str, limit: int = 5, session: Session = Depends(get_session)) -> StopArrivalsResponse:
    limit = min(max(limit, 1), 10)
    stop = session.get(BusStop, stop_id)
    if stop is None:
        raise HTTPException(status_code=404, detail="Bus stop not found")

    arrivals = generate_arrivals_for_stop(session, stop_id, limit)
    now = datetime.now(UTC)
    return StopArrivalsResponse(
        stop=BusStopRead.model_validate(stop),
        generated_at=now,
        arrivals=[arrival_to_read(arrival, now) for arrival in arrivals],
    )


@app.post("/button-presses", response_model=ButtonPressResponse, dependencies=[Depends(require_api_key)])
def record_button_press(payload: ButtonPressCreate, session: Session = Depends(get_session)) -> ButtonPressResponse:
    started = time.perf_counter()
    device = _get_or_create_device(payload, session)
    stop_id = payload.stop_id or device.stop_id
    if not stop_id:
        raise HTTPException(status_code=400, detail="No bus stop configured for device")

    stop = session.get(BusStop, stop_id)
    if stop is None:
        raise HTTPException(status_code=404, detail="Bus stop not found")

    press = ButtonPress(device_id=device.device_id, stop_id=stop_id)
    session.add(press)
    try:
        arrivals = generate_arrivals_for_stop(session, stop_id, get_settings().max_arrivals)
        spoken_text = build_announcement(arrivals, stop.stop_name)
        announcement = Announcement(
            device_id=device.device_id,
            stop_id=stop_id,
            spoken_text=spoken_text,
            arrival_count=len(arrivals),
        )
        press.handled_successfully = True
        press.response_ms = int((time.perf_counter() - started) * 1000)
        session.add(announcement)
        session.add(UsageLog(device_id=device.device_id, event_type="button_press", details={"stop_id": stop_id}))
        session.commit()
    except Exception as exc:
        press.handled_successfully = False
        press.error_message = str(exc)
        session.add(SystemError(device_id=device.device_id, component="api", message=str(exc)))
        session.commit()
        raise HTTPException(status_code=500, detail="Unable to process button press") from exc

    session.refresh(press)
    session.refresh(announcement)
    now = datetime.now(UTC)
    return ButtonPressResponse(
        press=ButtonPressRead.model_validate(press),
        announcement=AnnouncementRead.model_validate(announcement),
        arrivals=[arrival_to_read(arrival, now) for arrival in arrivals],
    )


@app.post("/usage-logs", status_code=201, dependencies=[Depends(require_api_key)])
def create_usage_log(payload: UsageLogCreate, session: Session = Depends(get_session)) -> dict[str, int]:
    log = UsageLog(**payload.model_dump())
    session.add(log)
    session.commit()
    return {"log_id": log.log_id}


@app.post("/device-health", response_model=DeviceHealthRead, dependencies=[Depends(require_api_key)])
def create_device_health(payload: DeviceHealthCreate, session: Session = Depends(get_session)) -> DeviceHealth:
    if session.get(Device, payload.device_id) is None:
        session.add(Device(device_id=payload.device_id, location_name="Unregistered prototype device"))
    health = DeviceHealth(**payload.model_dump())
    session.add(health)
    session.commit()
    session.refresh(health)
    return health


@app.get("/metrics", response_model=MetricsResponse, dependencies=[Depends(require_api_key)])
def metrics(session: Session = Depends(get_session)) -> MetricsResponse:
    button_presses = session.scalar(select(func.count()).select_from(ButtonPress)) or 0
    successful_presses = (
        session.scalar(select(func.count()).select_from(ButtonPress).where(ButtonPress.handled_successfully.is_(True))) or 0
    )
    announcements = session.scalar(select(func.count()).select_from(Announcement)) or 0
    system_errors = session.scalar(select(func.count()).select_from(SystemError)) or 0
    return MetricsResponse(
        button_presses=button_presses,
        successful_presses=successful_presses,
        announcements=announcements,
        system_errors=system_errors,
        success_rate=successful_presses / button_presses if button_presses else 0.0,
    )


def _get_or_create_device(payload: ButtonPressCreate, session: Session) -> Device:
    device = session.get(Device, payload.device_id)
    if device is None:
        device = Device(
            device_id=payload.device_id,
            stop_id=payload.stop_id,
            location_name="Prototype Raspberry Pi",
            hardware_model="Raspberry Pi 5",
        )
        session.add(device)
        session.flush()
    return device
