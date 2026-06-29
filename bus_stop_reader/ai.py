from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class DelayRiskEstimator:
    """Simple baseline AI component for prototype delay-risk prediction.

    This is intentionally transparent and deterministic. It can be replaced
    later by a trained model behind the same ``predict`` method.
    """

    peak_hour_bonus: int = 2
    frequent_route_bonus: int = 1

    def predict(self, route_number: str, expected_arrival: datetime, delay_minutes: int) -> str:
        score = delay_minutes
        if expected_arrival.hour in {7, 8, 9, 16, 17, 18}:
            score += self.peak_hour_bonus
        if route_number.upper() in {"7A", "12", "4A", "G1"}:
            score += self.frequent_route_bonus

        if score >= 8:
            return "high"
        if score >= 4:
            return "medium"
        return "low"
