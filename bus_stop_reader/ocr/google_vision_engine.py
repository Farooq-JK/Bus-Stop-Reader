from __future__ import annotations

from pathlib import Path

from bus_stop_reader.ocr.base import OcrResult


class GoogleVisionOcrEngine:
    name = "google_vision"

    def __init__(self) -> None:
        try:
            from google.cloud import vision
        except ImportError as exc:
            raise RuntimeError("google-cloud-vision is not installed. Install with: pip install -e '.[cloud]'") from exc
        self._vision = vision
        self._client = vision.ImageAnnotatorClient()

    def read(self, image_path: str | Path) -> OcrResult:
        content = Path(image_path).read_bytes()
        image = self._vision.Image(content=content)
        response = self._client.text_detection(image=image)
        if response.error.message:
            raise RuntimeError(response.error.message)
        annotations = response.text_annotations
        text = annotations[0].description.strip() if annotations else ""
        return OcrResult(text=text, confidence=None, engine=self.name, raw=response)
