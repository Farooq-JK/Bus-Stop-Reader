from __future__ import annotations

from datetime import UTC, datetime, timedelta
import random

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from bus_stop_reader.ai import DelayRiskEstimator
from bus_stop_reader.models import ArrivalInformation, BusStop


ROUTE_PATTERNS: dict[str, list[tuple[str, str, int]]] = {
    "BEL-CITY-HALL": [
        ("7A", "City Centre", 5),
        ("12", "Falls Road", 8),
        ("4A", "Queen's University", 12),
        ("G1", "West Belfast", 16),
        ("8B", "Malone Road", 21),
    ],
    "BEL-QUEENS": [
        ("4A", "City Centre", 4),
        ("8B", "Malone Road", 9),
        ("12", "Falls Road", 14),
    ],
}


def seed_reference_data(session: Session) -> None:
    stops = [
        BusStop(
            stop_id="BEL-CITY-HALL",
            stop_name="Belfast City Hall",
            locality="Belfast",
            latitude=54.5964,
            longitude=-5.9301,
        ),
        BusStop(
            stop_id="BEL-QUEENS",
            stop_name="Queen's University Belfast",
            locality="Belfast",
            latitude=54.5844,
            longitude=-5.9340,
        ),
    ]
    for stop in stops:
        if session.get(BusStop, stop.stop_id) is None:
            session.add(stop)
    session.commit()


def generate_arrivals_for_stop(session: Session, stop_id: str, limit: int = 5) -> list[ArrivalInformation]:
    stop = session.get(BusStop, stop_id)
    if stop is None:
        raise ValueError(f"Unknown bus stop: {stop_id}")

    now = datetime.now(UTC)
    rng = random.Random(f"{stop_id}:{now.strftime('%Y%m%d%H%M')}")
    estimator = DelayRiskEstimator()
    routes = ROUTE_PATTERNS.get(stop_id, ROUTE_PATTERNS["BEL-CITY-HALL"])

    session.execute(delete(ArrivalInformation).where(ArrivalInformation.stop_id == stop_id))
    arrivals: list[ArrivalInformation] = []
    for route_number, destination, base_minutes in routes[:limit]:
        delay_minutes = rng.choice([0, 0, 1, 2, 3, 5, 8])
        scheduled_arrival = now + timedelta(minutes=base_minutes)
        expected_arrival = scheduled_arrival + timedelta(minutes=delay_minutes)
        status = "delayed" if delay_minutes >= 5 else "on_time"
        arrivals.append(
            ArrivalInformation(
                stop_id=stop_id,
                route_number=route_number,
                destination=destination,
                scheduled_arrival=scheduled_arrival,
                expected_arrival=expected_arrival,
                delay_minutes=delay_minutes,
                status=status,
                ai_delay_risk=estimator.predict(route_number, expected_arrival, delay_minutes),
                generated_at=now,
            )
        )
    session.add_all(arrivals)
    session.commit()

    statement = (
        select(ArrivalInformation)
        .where(ArrivalInformation.stop_id == stop_id)
        .order_by(ArrivalInformation.expected_arrival.asc())
        .limit(limit)
    )
    return list(session.scalars(statement).all())
