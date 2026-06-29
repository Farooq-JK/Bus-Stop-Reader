from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class BusStopRead(BaseModel):
    stop_id: str
    stop_name: str
    locality: str
    latitude: float | None = None
    longitude: float | None = None
    active: bool

    model_config = {"from_attributes": True}


class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=3, max_length=80)
    stop_id: str | None = Field(default=None, max_length=80)
    location_name: str = Field(min_length=3, max_length=200)
    hardware_model: str | None = Field(default=None, max_length=120)


class DeviceRead(DeviceCreate):
    created_at: datetime

    model_config = {"from_attributes": True}


class ArrivalRead(BaseModel):
    arrival_id: int
    stop_id: str
    route_number: str
    destination: str
    scheduled_arrival: datetime
    expected_arrival: datetime
    due_in_minutes: int
    delay_minutes: int
    status: str
    ai_delay_risk: str
    generated_at: datetime

    model_config = {"from_attributes": True}


class StopArrivalsResponse(BaseModel):
    stop: BusStopRead
    generated_at: datetime
    arrivals: list[ArrivalRead]


class ButtonPressCreate(BaseModel):
    device_id: str = Field(min_length=3, max_length=80)
    stop_id: str | None = Field(default=None, max_length=80)


class ButtonPressRead(BaseModel):
    press_id: int
    device_id: str
    stop_id: str
    pressed_at: datetime
    handled_successfully: bool
    response_ms: int | None
    error_message: str | None

    model_config = {"from_attributes": True}


class AnnouncementRead(BaseModel):
    announcement_id: int
    device_id: str
    stop_id: str
    spoken_text: str
    arrival_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ButtonPressResponse(BaseModel):
    press: ButtonPressRead
    announcement: AnnouncementRead
    arrivals: list[ArrivalRead]


class DeviceHealthCreate(BaseModel):
    device_id: str = Field(min_length=3, max_length=80)
    status: str = Field(min_length=2, max_length=40)
    cpu_temp_c: float | None = None
    free_memory_mb: float | None = None
    network_connected: bool = True
    api_latency_ms: int | None = Field(default=None, ge=0)


class DeviceHealthRead(DeviceHealthCreate):
    health_id: int
    checked_at: datetime

    model_config = {"from_attributes": True}


class UsageLogCreate(BaseModel):
    device_id: str | None = Field(default=None, max_length=80)
    event_type: str = Field(min_length=2, max_length=80)
    details: dict[str, Any] = Field(default_factory=dict)


class MetricsResponse(BaseModel):
    button_presses: int
    successful_presses: int
    announcements: int
    system_errors: int
    success_rate: float


def arrival_to_read(arrival: Any, now: datetime | None = None) -> ArrivalRead:
    now = now or datetime.now(UTC)
    expected = arrival.expected_arrival
    if expected.tzinfo is None:
        expected = expected.replace(tzinfo=UTC)
    due_in_minutes = max(0, round((expected - now).total_seconds() / 60))
    return ArrivalRead(
        arrival_id=arrival.arrival_id,
        stop_id=arrival.stop_id,
        route_number=arrival.route_number,
        destination=arrival.destination,
        scheduled_arrival=arrival.scheduled_arrival,
        expected_arrival=arrival.expected_arrival,
        due_in_minutes=due_in_minutes,
        delay_minutes=arrival.delay_minutes,
        status=arrival.status,
        ai_delay_risk=arrival.ai_delay_risk,
        generated_at=arrival.generated_at,
    )
