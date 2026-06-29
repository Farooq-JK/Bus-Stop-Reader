from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class DeviceCreate(BaseModel):
    device_id: str
    location_name: str
    camera_profile: str | None = None


class DeviceRead(DeviceCreate):
    created_at: datetime

    model_config = {"from_attributes": True}


class OcrResultCreate(BaseModel):
    raw_text: str
    parsed_json: list[dict[str, Any]]
    spoken_text: str

    model_config = {"from_attributes": True}


class CaptureEventCreate(BaseModel):
    device_id: str
    image_path: str | None = None
    ocr_engine: str
    latency_ms: int = Field(ge=0)
    success: bool
    confidence: float | None = None
    error_type: str | None = None
    ocr_result: OcrResultCreate


class CaptureEventRead(BaseModel):
    event_id: int
    device_id: str
    captured_at: datetime
    image_path: str | None
    ocr_engine: str
    latency_ms: int
    success: bool
    confidence: float | None
    error_type: str | None
    ocr_result: OcrResultCreate | None = None

    model_config = {"from_attributes": True}


class ParseRequest(BaseModel):
    raw_text: str


class ParseResponse(BaseModel):
    arrivals: list[dict[str, Any]]
    spoken_text: str


class MetricsResponse(BaseModel):
    total_events: int
    successful_events: int
    success_rate: float
    average_latency_ms: float | None
