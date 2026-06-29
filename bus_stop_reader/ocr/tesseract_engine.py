from __future__ import annotations

from pathlib import Path

from bus_stop_reader.ocr.base import OcrResult


class TesseractOcrEngine:
    name = "tesseract"

    def __init__(self) -> None:
        try:
            import pytesseract
        except ImportError as exc:
            raise RuntimeError("pytesseract is not installed. Install with: pip install -e '.[tesseract]'") from exc
        self._pytesseract = pytesseract

    def read(self, image_path: str | Path) -> OcrResult:
        text = self._pytesseract.image_to_string(str(image_path), config="--psm 6")
        return OcrResult(text=text.strip(), confidence=None, engine=self.name)
