from __future__ import annotations

from datetime import UTC, datetime

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from bus_stop_reader.db import create_schema, get_session
from bus_stop_reader.models import CaptureEvent, Device, OcrResultRow
from bus_stop_reader.parser import arrivals_to_json, format_for_speech, parse_arrivals
from bus_stop_reader.schemas import (
    CaptureEventCreate,
    CaptureEventRead,
    DeviceCreate,
    DeviceRead,
    MetricsResponse,
    ParseRequest,
    ParseResponse,
)


app = FastAPI(
    title="Bus Stop Reader API",
    description="Backend for accessible bus-arrival display reader prototype.",
    version="0.1.0",
)


@app.on_event("startup")
def on_startup() -> None:
    create_schema()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/devices", response_model=DeviceRead)
def upsert_device(payload: DeviceCreate, session: Session = Depends(get_session)) -> Device:
    device = session.get(Device, payload.device_id)
    if device is None:
        device = Device(**payload.model_dump())
        session.add(device)
    else:
        device.location_name = payload.location_name
        device.camera_profile = payload.camera_profile
    session.commit()
    session.refresh(device)
    return device


@app.get("/devices", response_model=list[DeviceRead])
def list_devices(session: Session = Depends(get_session)) -> list[Device]:
    return list(session.scalars(select(Device).order_by(Device.created_at.desc())).all())


@app.post("/events", response_model=CaptureEventRead)
def create_event(payload: CaptureEventCreate, session: Session = Depends(get_session)) -> CaptureEvent:
    if session.get(Device, payload.device_id) is None:
        session.add(Device(device_id=payload.device_id, location_name="Unknown prototype location"))
    event = CaptureEvent(
        device_id=payload.device_id,
        captured_at=datetime.now(UTC),
        image_path=payload.image_path,
        ocr_engine=payload.ocr_engine,
        latency_ms=payload.latency_ms,
        success=payload.success,
        confidence=payload.confidence,
        error_type=payload.error_type,
    )
    session.add(event)
    session.flush()
    session.add(OcrResultRow(event_id=event.event_id, **payload.ocr_result.model_dump()))
    session.commit()
    return _get_event_or_404(event.event_id, session)


@app.get("/events", response_model=list[CaptureEventRead])
def list_events(limit: int = 50, session: Session = Depends(get_session)) -> list[CaptureEvent]:
    statement = (
        select(CaptureEvent)
        .options(joinedload(CaptureEvent.ocr_result))
        .order_by(CaptureEvent.captured_at.desc())
        .limit(min(limit, 500))
    )
    return list(session.scalars(statement).all())


@app.post("/parse", response_model=ParseResponse)
def parse_text(payload: ParseRequest) -> ParseResponse:
    arrivals = parse_arrivals(payload.raw_text)
    return ParseResponse(arrivals=arrivals_to_json(arrivals), spoken_text=format_for_speech(arrivals))


@app.get("/metrics", response_model=MetricsResponse)
def metrics(session: Session = Depends(get_session)) -> MetricsResponse:
    total = session.scalar(select(func.count()).select_from(CaptureEvent)) or 0
    successful = session.scalar(select(func.count()).select_from(CaptureEvent).where(CaptureEvent.success.is_(True))) or 0
    avg_latency = session.scalar(select(func.avg(CaptureEvent.latency_ms)))
    return MetricsResponse(
        total_events=total,
        successful_events=successful,
        success_rate=successful / total if total else 0.0,
        average_latency_ms=float(avg_latency) if avg_latency is not None else None,
    )


def _get_event_or_404(event_id: int, session: Session) -> CaptureEvent:
    statement = (
        select(CaptureEvent)
        .options(joinedload(CaptureEvent.ocr_result))
        .where(CaptureEvent.event_id == event_id)
    )
    event = session.scalar(statement)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
