from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import time
from typing import Any

from bus_stop_reader.parser import arrivals_to_json, parse_arrivals


@dataclass(slots=True)
class EvaluationResult:
    image: str
    route_accuracy: float
    destination_accuracy: float
    due_accuracy: float
    exact_row_accuracy: float
    latency_ms: int
    raw_text: str
    predicted: list[dict[str, Any]]
    expected: list[dict[str, Any]]


def evaluate_labels(label_path: str | Path, engine_name: str) -> list[EvaluationResult]:
    from bus_stop_reader.ocr import get_ocr_engine

    labels_file = Path(label_path)
    labels = json.loads(labels_file.read_text(encoding="utf-8"))
    engine = get_ocr_engine(engine_name)
    results = []

    for item in labels["images"]:
        image_path = labels_file.parent / item["file"]
        ocr_input = image_path
        if engine.name != "mock":
            from bus_stop_reader.preprocessing import load_image, preprocess_for_ocr, save_image

            processed_path = image_path.with_name(f"{image_path.stem}_eval{image_path.suffix}")
            save_image(processed_path, preprocess_for_ocr(load_image(image_path)))
            ocr_input = processed_path

        started = time.perf_counter()
        ocr_result = engine.read(ocr_input)
        latency_ms = int((time.perf_counter() - started) * 1000)
        predicted = arrivals_to_json(parse_arrivals(ocr_result.text))
        expected = item["expected"]
        results.append(
            EvaluationResult(
                image=item["file"],
                route_accuracy=_field_accuracy(predicted, expected, "route"),
                destination_accuracy=_field_accuracy(predicted, expected, "destination"),
                due_accuracy=_field_accuracy(predicted, expected, "due"),
                exact_row_accuracy=_exact_row_accuracy(predicted, expected),
                latency_ms=latency_ms,
                raw_text=ocr_result.text,
                predicted=predicted,
                expected=expected,
            )
        )
    return results


def summarize(results: list[EvaluationResult]) -> dict[str, float | int | None]:
    if not results:
        return {
            "images": 0,
            "route_accuracy": None,
            "destination_accuracy": None,
            "due_accuracy": None,
            "exact_row_accuracy": None,
            "average_latency_ms": None,
        }
    return {
        "images": len(results),
        "route_accuracy": _avg(result.route_accuracy for result in results),
        "destination_accuracy": _avg(result.destination_accuracy for result in results),
        "due_accuracy": _avg(result.due_accuracy for result in results),
        "exact_row_accuracy": _avg(result.exact_row_accuracy for result in results),
        "average_latency_ms": _avg(result.latency_ms for result in results),
    }


def _field_accuracy(predicted: list[dict[str, Any]], expected: list[dict[str, Any]], field: str) -> float:
    if not expected:
        return 1.0 if not predicted else 0.0
    total = max(len(expected), len(predicted))
    matches = 0
    for index in range(min(len(expected), len(predicted))):
        if _normalize(predicted[index].get(field)) == _normalize(expected[index].get(field)):
            matches += 1
    return matches / total


def _exact_row_accuracy(predicted: list[dict[str, Any]], expected: list[dict[str, Any]]) -> float:
    if not expected:
        return 1.0 if not predicted else 0.0
    total = max(len(expected), len(predicted))
    matches = 0
    for index in range(min(len(expected), len(predicted))):
        if all(_normalize(predicted[index].get(field)) == _normalize(expected[index].get(field)) for field in ("route", "destination", "due")):
            matches += 1
    return matches / total


def _normalize(value: Any) -> str:
    return str(value or "").strip().lower()


def _avg(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate OCR engine against labelled arrival-screen images.")
    parser.add_argument("labels", help="Path to labels.json")
    parser.add_argument("--engine", default="mock", help="OCR engine: paddle, easyocr, tesseract, google_vision, mock")
    parser.add_argument("--json", action="store_true", help="Print full JSON results")
    args = parser.parse_args()
    results = evaluate_labels(args.labels, args.engine)
    print(json.dumps([result.__dict__ for result in results] if args.json else summarize(results), indent=2))


if __name__ == "__main__":
    main()
