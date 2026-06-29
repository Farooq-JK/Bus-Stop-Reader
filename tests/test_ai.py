from __future__ import annotations

from datetime import UTC, datetime

from bus_stop_reader.ai import DelayRiskEstimator


def test_delay_risk_estimator_flags_high_peak_delay() -> None:
    estimator = DelayRiskEstimator()

    risk = estimator.predict("7A", datetime(2026, 1, 1, 8, 30, tzinfo=UTC), delay_minutes=5)

    assert risk == "high"


def test_delay_risk_estimator_keeps_low_risk_simple_case() -> None:
    estimator = DelayRiskEstimator()

    risk = estimator.predict("99", datetime(2026, 1, 1, 12, 30, tzinfo=UTC), delay_minutes=0)

    assert risk == "low"
