from functools import lru_cache
import os

from pydantic import BaseModel


class Settings(BaseModel):
    database_url: str = "sqlite:///./bus_reader.sqlite3"
    api_base_url: str = "http://localhost:8000"
    api_key: str | None = None
    device_id: str = "lab-pi-001"
    bus_stop_id: str = "BEL-CITY-HALL"
    location_name: str = "Belfast lab prototype"
    mock_hardware: bool = True
    button_pin: int = 17
    led_pin: int = 27
    speech_engine: str = "console"
    tts_rate: int = 165
    tts_volume: float = 1.0
    request_timeout_seconds: float = 5.0
    max_arrivals: int = 5


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=_env("DATABASE_URL", "sqlite:///./bus_reader.sqlite3"),
        api_base_url=_env("API_BASE_URL", "http://localhost:8000"),
        api_key=_env_optional("API_KEY"),
        device_id=_env("DEVICE_ID", "lab-pi-001"),
        bus_stop_id=_env("BUS_STOP_ID", "BEL-CITY-HALL"),
        location_name=_env("LOCATION_NAME", "Belfast lab prototype"),
        mock_hardware=_env_bool("MOCK_HARDWARE", True),
        button_pin=int(_env("BUTTON_PIN", "17")),
        led_pin=int(_env("LED_PIN", "27")),
        speech_engine=_env("SPEECH_ENGINE", "console"),
        tts_rate=int(_env("TTS_RATE", "165")),
        tts_volume=float(_env("TTS_VOLUME", "1.0")),
        request_timeout_seconds=float(_env("REQUEST_TIMEOUT_SECONDS", "5.0")),
        max_arrivals=int(_env("MAX_ARRIVALS", "5")),
    )


def _env(name: str, default: str) -> str:
    return os.getenv(f"BUS_READER_{name}", default)


def _env_optional(name: str) -> str | None:
    value = os.getenv(f"BUS_READER_{name}")
    return value if value else None


def _env_bool(name: str, default: bool) -> bool:
    value = _env(name, str(default)).strip().lower()
    return value in {"1", "true", "yes", "on"}
