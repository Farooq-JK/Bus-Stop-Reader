from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any

import requests


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TransportApiClient:
    base_url: str
    api_key: str | None = None
    timeout_seconds: float = 5.0

    def record_button_press(self, device_id: str, stop_id: str) -> dict[str, Any]:
        payload = {"device_id": device_id, "stop_id": stop_id}
        response = requests.post(
            f"{self.base_url.rstrip('/')}/button-presses",
            json=payload,
            headers=self._headers(),
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    def report_health(
        self,
        device_id: str,
        status: str,
        api_latency_ms: int | None = None,
        network_connected: bool = True,
    ) -> None:
        payload = {
            "device_id": device_id,
            "status": status,
            "network_connected": network_connected,
            "api_latency_ms": api_latency_ms,
        }
        try:
            response = requests.post(
                f"{self.base_url.rstrip('/')}/device-health",
                json=payload,
                headers=self._headers(),
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
        except requests.RequestException:
            logger.exception("Failed to report device health")

    def _headers(self) -> dict[str, str]:
        return {"X-API-Key": self.api_key} if self.api_key else {}
