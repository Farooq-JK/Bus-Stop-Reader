from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Device(Base):
    __tablename__ = "devices"

    device_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    camera_profile: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    events: Mapped[list[CaptureEvent]] = relationship(back_populates="device")


class CaptureEvent(Base):
    __tablename__ = "capture_events"

    event_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(ForeignKey("devices.device_id"), index=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True)
    image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    ocr_engine: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    error_type: Mapped[str | None] = mapped_column(String(120), nullable=True)

    device: Mapped[Device] = relationship(back_populates="events")
    ocr_result: Mapped[OcrResultRow | None] = relationship(back_populates="event", uselist=False)


class OcrResultRow(Base):
    __tablename__ = "ocr_results"

    result_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("capture_events.event_id"), index=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    parsed_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    spoken_text: Mapped[str] = mapped_column(Text, nullable=False)

    event: Mapped[CaptureEvent] = relationship(back_populates="ocr_result")


class EvaluationLabel(Base):
    __tablename__ = "evaluation_labels"

    image_id: Mapped[str] = mapped_column(String(200), primary_key=True)
    expected_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    condition_tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
