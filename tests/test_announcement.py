from __future__ import annotations

from datetime import UTC, datetime, timedelta

from bus_stop_reader.announcement import build_announcement
from bus_stop_reader.models import ArrivalInformation


def test_build_announcement_uses_structured_arrivals() -> None:
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    arrivals = [
        ArrivalInformation(
            arrival_id=1,
            stop_id="BEL-CITY-HALL",
            route_number="7A",
            destination="City Centre",
            scheduled_arrival=now + timedelta(minutes=5),
            expected_arrival=now + timedelta(minutes=5),
            delay_minutes=0,
            status="on_time",
            ai_delay_risk="low",
        )
    ]

    spoken = build_announcement(arrivals, "Belfast City Hall", now)

    assert "The next buses from Belfast City Hall are:" in spoken
    assert "Bus 7A to City Centre arriving in 5 minutes." in spoken


def test_build_announcement_handles_empty_arrivals() -> None:
    spoken = build_announcement([], "Belfast City Hall")

    assert "No upcoming buses" in spoken
