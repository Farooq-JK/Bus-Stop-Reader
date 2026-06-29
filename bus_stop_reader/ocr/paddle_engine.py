from __future__ import annotations

from pathlib import Path

from bus_stop_reader.ocr.base import OcrResult


class PaddleOcrEngine:
    name = "paddle"

    def __init__(self) -> None:
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise RuntimeError("PaddleOCR is not installed. Install with: pip install -e '.[paddle]'") from exc
        self._ocr = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)

    def read(self, image_path: str | Path) -> OcrResult:
        result = self._ocr.ocr(str(image_path), cls=True)
        lines = []
        confidences = []
        for page in result or []:
            for item in page or []:
                text, confidence = item[1]
                lines.append(str(text))
                confidences.append(float(confidence))
        avg_confidence = sum(confidences) / len(confidences) if confidences else None
        return OcrResult(text="\n".join(lines), confidence=avg_confidence, engine=self.name, raw=result)
