from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class BusStop(Base):
    __tablename__ = "bus_stops"

    stop_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    stop_name: Mapped[str] = mapped_column(String(200), nullable=False)
    locality: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    arrivals: Mapped[list[ArrivalInformation]] = relationship(back_populates="stop")
    announcements: Mapped[list[Announcement]] = relationship(back_populates="stop")
    button_presses: Mapped[list[ButtonPress]] = relationship(back_populates="stop")


class Device(Base):
    __tablename__ = "devices"

    device_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    stop_id: Mapped[str | None] = mapped_column(ForeignKey("bus_stops.stop_id"), nullable=True, index=True)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    hardware_model: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    announcements: Mapped[list[Announcement]] = relationship(back_populates="device")
    button_presses: Mapped[list[ButtonPress]] = relationship(back_populates="device")
    health_checks: Mapped[list[DeviceHealth]] = relationship(back_populates="device")


class ArrivalInformation(Base):
    __tablename__ = "arrival_information"

    arrival_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stop_id: Mapped[str] = mapped_column(ForeignKey("bus_stops.stop_id"), index=True)
    route_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    destination: Mapped[str] = mapped_column(String(160), nullable=False)
    scheduled_arrival: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    expected_arrival: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    delay_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="on_time", index=True)
    ai_delay_risk: Mapped[str] = mapped_column(String(20), nullable=False, default="low", index=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True)

    stop: Mapped[BusStop] = relationship(back_populates="arrivals")


class Announcement(Base):
    __tablename__ = "announcements"

    announcement_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(ForeignKey("devices.device_id"), index=True)
    stop_id: Mapped[str] = mapped_column(ForeignKey("bus_stops.stop_id"), index=True)
    spoken_text: Mapped[str] = mapped_column(Text, nullable=False)
    arrival_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True)

    device: Mapped[Device] = relationship(back_populates="announcements")
    stop: Mapped[BusStop] = relationship(back_populates="announcements")


class ButtonPress(Base):
    __tablename__ = "button_presses"

    press_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(ForeignKey("devices.device_id"), index=True)
    stop_id: Mapped[str] = mapped_column(ForeignKey("bus_stops.stop_id"), index=True)
    pressed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True)
    handled_successfully: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    response_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    device: Mapped[Device] = relationship(back_populates="button_presses")
    stop: Mapped[BusStop] = relationship(back_populates="button_presses")


class UsageLog(Base):
    __tablename__ = "usage_logs"

    log_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))


class SystemError(Base):
    __tablename__ = "system_errors"

    error_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    component: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    traceback: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True)


class DeviceHealth(Base):
    __tablename__ = "device_health"

    health_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(ForeignKey("devices.device_id"), index=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), index=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    cpu_temp_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    free_memory_mb: Mapped[float | None] = mapped_column(Float, nullable=True)
    network_connected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    api_latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    device: Mapped[Device] = relationship(back_populates="health_checks")
