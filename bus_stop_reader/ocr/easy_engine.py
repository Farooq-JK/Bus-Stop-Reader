from __future__ import annotations

from pathlib import Path

from bus_stop_reader.ocr.base import OcrResult


class EasyOcrEngine:
    name = "easyocr"

    def __init__(self) -> None:
        try:
            import easyocr
        except ImportError as exc:
            raise RuntimeError("EasyOCR is not installed. Install with: pip install -e '.[easyocr]'") from exc
        self._reader = easyocr.Reader(["en"], gpu=False)

    def read(self, image_path: str | Path) -> OcrResult:
        result = self._reader.readtext(str(image_path))
        lines = [str(item[1]) for item in result]
        confidences = [float(item[2]) for item in result]
        avg_confidence = sum(confidences) / len(confidences) if confidences else None
        return OcrResult(text="\n".join(lines), confidence=avg_confidence, engine=self.name, raw=result)
