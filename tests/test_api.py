from __future__ import annotations

from fastapi.testclient import TestClient

from bus_stop_reader.api import app
from bus_stop_reader.db import create_schema, session_scope
from bus_stop_reader.simulator import seed_reference_data


def test_arrivals_endpoint_returns_structured_bus_data() -> None:
    create_schema()
    with session_scope() as session:
        seed_reference_data(session)

    with TestClient(app) as client:
        response = client.get("/stops/BEL-CITY-HALL/arrivals")

    assert response.status_code == 200
    body = response.json()
    assert body["stop"]["stop_id"] == "BEL-CITY-HALL"
    assert body["arrivals"]
    assert {"route_number", "destination", "due_in_minutes", "ai_delay_risk"} <= set(body["arrivals"][0])


def test_demo_page_is_available() -> None:
    with TestClient(app) as client:
        response = client.get("/demo")

    assert response.status_code == 200
    assert "Electronic Bus Stop Display" in response.text
    assert "Press for audio" in response.text
    assert "speechSynthesis" in response.text


def test_button_press_endpoint_returns_speakable_announcement() -> None:
    create_schema()
    with session_scope() as session:
        seed_reference_data(session)

    with TestClient(app) as client:
        response = client.post(
            "/button-presses",
            json={"device_id": "lab-pi-001", "stop_id": "BEL-CITY-HALL"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["press"]["handled_successfully"] is True
    assert "The next buses from Belfast City Hall are:" in body["announcement"]["spoken_text"]
