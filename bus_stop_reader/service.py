from __future__ import annotations

import logging
import time

import requests

from bus_stop_reader.api_client import TransportApiClient
from bus_stop_reader.config import get_settings
from bus_stop_reader.hardware import get_button, get_status_led
from bus_stop_reader.tts import get_speech_engine


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


def process_once() -> str:
    settings = get_settings()
    client = TransportApiClient(
        base_url=settings.api_base_url,
        api_key=settings.api_key,
        timeout_seconds=settings.request_timeout_seconds,
    )
    speech = get_speech_engine(settings.speech_engine, settings.tts_rate, settings.tts_volume)

    started = time.perf_counter()
    response = client.record_button_press(settings.device_id, settings.bus_stop_id)
    latency_ms = int((time.perf_counter() - started) * 1000)
    spoken_text = response["announcement"]["spoken_text"]
    speech.speak(spoken_text)
    client.report_health(settings.device_id, status="ok", api_latency_ms=latency_ms)
    logger.info("Announcement completed", extra={"device_id": settings.device_id, "latency_ms": latency_ms})
    return spoken_text


def run_forever() -> None:
    settings = get_settings()
    button = get_button(settings.mock_hardware, settings.button_pin)
    status_led = get_status_led(settings.mock_hardware, settings.led_pin)
    speech = get_speech_engine(settings.speech_engine, settings.tts_rate, settings.tts_volume)

    logger.info("Bus stop reader ready", extra={"device_id": settings.device_id, "stop_id": settings.bus_stop_id})
    while True:
        status_led.off()
        button.wait_for_press()
        status_led.on()
        try:
            process_once()
            status_led.blink()
        except requests.RequestException:
            logger.exception("Transport API request failed")
            speech.speak("Sorry, bus arrival information is not available right now. Please try again shortly.")
            status_led.blink()
        except Exception:
            logger.exception("Unexpected Raspberry Pi application error")
            speech.speak("Sorry, there was a system error. Please try again shortly.")
            status_led.blink()


if __name__ == "__main__":
    run_forever()
