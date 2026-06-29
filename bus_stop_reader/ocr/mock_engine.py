from __future__ import annotations

from pathlib import Path

from bus_stop_reader.ocr.base import OcrResult


class MockOcrEngine:
    name = "mock"

    def read(self, image_path: str | Path) -> OcrResult:
        sidecar = Path(image_path).with_suffix(".txt")
        if sidecar.exists():
            text = sidecar.read_text(encoding="utf-8")
        else:
            text = "4A City Centre 3 mins\n8B Malone 12 mins\nG1 West Belfast due"
        return OcrResult(text=text, confidence=0.99, engine=self.name)
