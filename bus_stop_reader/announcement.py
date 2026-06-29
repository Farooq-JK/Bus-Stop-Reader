from __future__ import annotations

from datetime import UTC, datetime

from bus_stop_reader.models import ArrivalInformation


def build_announcement(arrivals: list[ArrivalInformation], stop_name: str, now: datetime | None = None) -> str:
    if not arrivals:
        return f"No upcoming buses are currently available for {stop_name}. Please try again shortly."

    now = now or datetime.now(UTC)
    lines = [f"The next buses from {stop_name} are:"]
    for arrival in arrivals:
        minutes = _minutes_until(arrival.expected_arrival, now)
        due_text = "due now" if minutes <= 0 else f"arriving in {minutes} minute{'s' if minutes != 1 else ''}"
        lines.append(f"Bus {arrival.route_number} to {arrival.destination} {due_text}.")
    return " ".join(lines)


def _minutes_until(expected_arrival: datetime, now: datetime) -> int:
    if expected_arrival.tzinfo is None:
        expected_arrival = expected_arrival.replace(tzinfo=UTC)
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    return max(0, round((expected_arrival - now).total_seconds() / 60))
