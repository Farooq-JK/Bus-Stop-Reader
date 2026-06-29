from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path
import sqlite3
import time

from bus_stop_reader.config import get_settings
from bus_stop_reader.hardware import get_button, get_camera
from bus_stop_reader.ocr import get_ocr_engine
from bus_stop_reader.parser import arrivals_to_json, format_for_speech, parse_arrivals
from bus_stop_reader.tts import get_speech_engine


def process_once() -> str:
    settings = get_settings()
    _create_schema_if_available()

    camera = get_camera(settings.mock_hardware)
    ocr = get_ocr_engine(settings.ocr_engine if not settings.mock_hardware else "mock")
    speech = get_speech_engine("console" if settings.mock_hardware else "pyttsx3", settings.tts_rate, settings.tts_volume)

    capture_path = camera.capture(settings.capture_path)
    ocr_input = capture_path

    if ocr.name != "mock":
        from bus_stop_reader.preprocessing import load_image, preprocess_for_ocr, save_image

        image = load_image(capture_path)
        preprocessed_path = capture_path.with_name(f"{capture_path.stem}_preprocessed{capture_path.suffix}")
        save_image(preprocessed_path, preprocess_for_ocr(image))
        ocr_input = preprocessed_path

    started = time.perf_counter()
    result = ocr.read(ocr_input)
    latency_ms = int((time.perf_counter() - started) * 1000)
    arrivals = parse_arrivals(result.text)
    spoken_text = format_for_speech(arrivals)

    _log_result(
        image_path=capture_path,
        engine=result.engine,
        latency_ms=latency_ms,
        confidence=result.confidence,
        raw_text=result.text,
        parsed_json=arrivals_to_json(arrivals),
        spoken_text=spoken_text,
        success=bool(arrivals),
    )
    speech.speak(spoken_text)
    return spoken_text


def run_forever() -> None:
    settings = get_settings()
    _create_schema_if_available()
    button = get_button(settings.mock_hardware, settings.button_pin)
    print(f"Bus Stop Reader ready for {settings.location_name}.")
    while True:
        button.wait_for_press()
        try:
            process_once()
        except Exception as exc:
            print(f"[error] {exc}")
            get_speech_engine("console" if settings.mock_hardware else "pyttsx3").speak(
                "Sorry, there was a system error reading the display."
            )


def _log_result(
    image_path: Path,
    engine: str,
    latency_ms: int,
    confidence: float | None,
    raw_text: str,
    parsed_json: list[dict],
    spoken_text: str,
    success: bool,
) -> None:
    settings = get_settings()
    try:
        from bus_stop_reader.db import session_scope
        from bus_stop_reader.models import CaptureEvent, Device, OcrResultRow
    except ImportError:
        _log_result_sqlite_fallback(image_path, engine, latency_ms, confidence, raw_text, parsed_json, spoken_text, success)
        return

    with session_scope() as session:
        if session.get(Device, settings.device_id) is None:
            session.add(Device(device_id=settings.device_id, location_name=settings.location_name, camera_profile="lab"))
        event = CaptureEvent(
            device_id=settings.device_id,
            captured_at=datetime.now(UTC),
            image_path=str(image_path) if settings.save_images else None,
            ocr_engine=engine,
            latency_ms=latency_ms,
            success=success,
            confidence=confidence,
            error_type=None if success else "parse_failed",
        )
        session.add(event)
        session.flush()
        session.add(OcrResultRow(event_id=event.event_id, raw_text=raw_text, parsed_json=parsed_json, spoken_text=spoken_text))


def _create_schema_if_available() -> None:
    try:
        from bus_stop_reader.db import create_schema
    except ImportError:
        _create_sqlite_fallback_schema()
        return
    create_schema()


def _sqlite_fallback_path() -> Path:
    settings = get_settings()
    if settings.database_url.startswith("sqlite:///"):
        return Path(settings.database_url.removeprefix("sqlite:///"))
    return Path("bus_reader.sqlite3")


def _create_sqlite_fallback_schema() -> None:
    path = _sqlite_fallback_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS capture_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                captured_at TEXT NOT NULL,
                image_path TEXT,
                ocr_engine TEXT NOT NULL,
                latency_ms INTEGER NOT NULL,
                success INTEGER NOT NULL,
                confidence REAL,
                error_type TEXT,
                raw_text TEXT NOT NULL,
                parsed_json TEXT NOT NULL,
                spoken_text TEXT NOT NULL
            )
            """
        )


def _log_result_sqlite_fallback(
    image_path: Path,
    engine: str,
    latency_ms: int,
    confidence: float | None,
    raw_text: str,
    parsed_json: list[dict],
    spoken_text: str,
    success: bool,
) -> None:
    settings = get_settings()
    _create_sqlite_fallback_schema()
    with sqlite3.connect(_sqlite_fallback_path()) as connection:
        connection.execute(
            """
            INSERT INTO capture_events (
                device_id, captured_at, image_path, ocr_engine, latency_ms,
                success, confidence, error_type, raw_text, parsed_json, spoken_text
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                settings.device_id,
                datetime.now(UTC).isoformat(),
                str(image_path) if settings.save_images else None,
                engine,
                latency_ms,
                1 if success else 0,
                confidence,
                None if success else "parse_failed",
                raw_text,
                json.dumps(parsed_json),
                spoken_text,
            ),
        )


if __name__ == "__main__":
    run_forever()
