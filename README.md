# Bus Stop Reader

Accessible bus arrival display reader prototype for Belfast-style bus stops.

The prototype uses a Raspberry Pi, button, camera, local OCR, SQL logging, and
text-to-speech. Local OCR is the primary path; cloud OCR is available as a
comparison or backup.

## Architecture

```text
Button -> Raspberry Pi Python service -> Camera capture -> OpenCV preprocessing
       -> Local OCR -> Arrival parser -> Offline TTS -> Speaker
       -> SQLite local log -> FastAPI backend -> PostgreSQL analytics
```

## Features

- Raspberry Pi button/camera workflow with mock hardware mode.
- OCR adapters for PaddleOCR, EasyOCR, Tesseract, Google Vision, and mock OCR.
- OpenCV preprocessing for display screenshots.
- Parser for route, destination, and arrival time rows.
- Text-to-speech output.
- SQLite/PostgreSQL logging.
- FastAPI backend with devices, events, parsing, and metrics endpoints.
- Docker Compose backend with PostgreSQL.
- Mock Belfast-style display generator.
- OCR evaluation harness.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m unittest discover tests
```

Run the API:

```powershell
uvicorn bus_stop_reader.api:app --reload
```

Generate mock screens:

```powershell
python scripts/generate_mock_screens.py --out data/mock_screens --count 10
```

Evaluate OCR:

```powershell
python -m bus_stop_reader.evaluation data/mock_screens/labels.json --engine mock
```

Run the Raspberry Pi service in mock mode:

```powershell
$env:BUS_READER_MOCK_HARDWARE="true"
$env:BUS_READER_OCR_ENGINE="mock"
python -m bus_stop_reader.service
```

## Docker Backend

```bash
docker compose up --build
```

The API runs at `http://localhost:8000`.

## Raspberry Pi Hardware

Suggested prototype parts:

- Raspberry Pi 4 or 5.
- Raspberry Pi Camera Module 3 or USB webcam.
- Large tactile GPIO push button.
- USB or powered speaker.
- Breadboard/jumper wires.
- Laptop/tablet mock bus display for lab testing.

## Privacy

Do not store raw public-space images by default in real deployments. This
prototype logs image paths and OCR text for evaluation only.
