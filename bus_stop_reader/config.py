from functools import lru_cache
import os
from pathlib import Path

from pydantic import BaseModel


class Settings(BaseModel):
    database_url: str = "sqlite:///./bus_reader.sqlite3"
    device_id: str = "lab-pi-001"
    location_name: str = "Belfast lab prototype"
    ocr_engine: str = "paddle"
    mock_hardware: bool = True
    button_pin: int = 17
    capture_path: Path = Path("./data/latest_capture.jpg")
    save_images: bool = True
    api_base_url: str = "http://localhost:8000"
    tts_rate: int = 165
    tts_volume: float = 1.0
    min_confidence: float = 0.45


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=_env("DATABASE_URL", "sqlite:///./bus_reader.sqlite3"),
        device_id=_env("DEVICE_ID", "lab-pi-001"),
        location_name=_env("LOCATION_NAME", "Belfast lab prototype"),
        ocr_engine=_env("OCR_ENGINE", "paddle"),
        mock_hardware=_env_bool("MOCK_HARDWARE", True),
        button_pin=int(_env("BUTTON_PIN", "17")),
        capture_path=Path(_env("CAPTURE_PATH", "./data/latest_capture.jpg")),
        save_images=_env_bool("SAVE_IMAGES", True),
        api_base_url=_env("API_BASE_URL", "http://localhost:8000"),
        tts_rate=int(_env("TTS_RATE", "165")),
        tts_volume=float(_env("TTS_VOLUME", "1.0")),
        min_confidence=float(_env("MIN_CONFIDENCE", "0.45")),
    )


def _env(name: str, default: str) -> str:
    return os.getenv(f"BUS_READER_{name}", default)


def _env_bool(name: str, default: bool) -> bool:
    value = _env(name, str(default)).strip().lower()
    return value in {"1", "true", "yes", "on"}
