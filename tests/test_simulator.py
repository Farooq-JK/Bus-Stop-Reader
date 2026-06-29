from __future__ import annotations

from bus_stop_reader.db import create_schema, session_scope
from bus_stop_reader.simulator import generate_arrivals_for_stop, seed_reference_data


def test_simulator_generates_arrivals_for_seeded_stop() -> None:
    create_schema()
    with session_scope() as session:
        seed_reference_data(session)
        arrivals = generate_arrivals_for_stop(session, "BEL-CITY-HALL", limit=3)

    assert len(arrivals) == 3
    assert arrivals[0].stop_id == "BEL-CITY-HALL"
    assert arrivals[0].route_number


def test_simulator_rejects_unknown_stop() -> None:
    create_schema()
    with session_scope() as session:
        seed_reference_data(session)
        try:
            generate_arrivals_for_stop(session, "UNKNOWN")
        except ValueError:
            return

    raise AssertionError("Expected ValueError for an unknown stop")
