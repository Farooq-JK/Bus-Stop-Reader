from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(slots=True)
class OcrResult:
    text: str
    confidence: float | None = None
    engine: str = "unknown"
    raw: object | None = None


class OcrEngine(Protocol):
    name: str

    def read(self, image_path: str | Path) -> OcrResult:
        ...


def get_ocr_engine(name: str) -> OcrEngine:
    key = name.lower().strip()
    if key == "paddle":
        from bus_stop_reader.ocr.paddle_engine import PaddleOcrEngine

        return PaddleOcrEngine()
    if key == "easyocr":
        from bus_stop_reader.ocr.easy_engine import EasyOcrEngine

        return EasyOcrEngine()
    if key == "tesseract":
        from bus_stop_reader.ocr.tesseract_engine import TesseractOcrEngine

        return TesseractOcrEngine()
    if key == "google_vision":
        from bus_stop_reader.ocr.google_vision_engine import GoogleVisionOcrEngine

        return GoogleVisionOcrEngine()
    if key == "mock":
        from bus_stop_reader.ocr.mock_engine import MockOcrEngine

        return MockOcrEngine()
    raise ValueError(f"Unsupported OCR engine: {name}")
