# Accessible Bus Stop Reader Prototype

This is a final-year software prototype for helping visually impaired passengers at bus stops.

The prototype shows bus arrival times, lets the user press a large accessibility button, and reads the bus timings aloud. It uses a simulated transport authority backend instead of a real bus company API.

## What The Prototype Demonstrates

- A simulated electronic bus stop display.
- A large accessibility button.
- Spoken bus arrival announcements.
- A FastAPI backend.
- Structured JSON bus arrival data.
- SQL database logging.
- Basic AI delay-risk estimation.
- API tests and linting.
- A browser-based demo that works without Raspberry Pi hardware.

The prototype does **not** use camera/OCR. It assumes the accessibility device receives the same structured data that powers the electronic bus stop display.

## Run The Application

From this folder:

```powershell
cd "C:\Users\faroo\OneDrive\Documents\New project\bus-stop_reader"
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m uvicorn bus_stop_reader.api:app --host 127.0.0.1 --port 8010
```

Open the prototype demo:

```text
http://127.0.0.1:8010/demo
```

Open the API documentation:

```text
http://127.0.0.1:8010/docs
```

## How To Use The Demo

1. Open `/demo`.
2. Check that the simulated bus display shows arrivals.
3. Click **Press for audio**.
4. The app fetches bus timings, creates an announcement, and reads it aloud.
5. Use **Repeat audio** to hear the announcement again.

## Run Tests

```powershell
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m pytest
```

Run linting:

```powershell
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m ruff check bus_stop_reader tests
```

## Main Documentation

Read the full project documentation here:

[docs/project-documentation.md](docs/project-documentation.md)

Supporting documents:

- [docs/architecture.md](docs/architecture.md)
- [docs/development-plan.md](docs/development-plan.md)

## Prototype Status

The application is complete enough for a software prototype demonstration. It is not a production transport system and does not connect to a real transport authority API.
