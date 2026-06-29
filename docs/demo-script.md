# Prototype Demo Script

Use this script when demonstrating the application.

## Setup

Start the backend:

```powershell
cd "C:\Users\faroo\OneDrive\Documents\New project\bus-stop_reader"
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m uvicorn bus_stop_reader.api:app --host 127.0.0.1 --port 8010
```

Open:

```text
http://127.0.0.1:8010/demo
```

## What To Say

This prototype supports visually impaired passengers at bus stops. It does not use a camera or OCR. Instead, it simulates access to the same structured bus arrival data that powers an electronic bus stop display.

The left side of the screen represents the electronic bus stop display. The right side represents the accessibility device. In a real system, this would be a Raspberry Pi with a physical button and speaker.

When the passenger presses the accessibility button, the system retrieves the latest arrivals, generates a spoken announcement, reads it aloud, and logs the interaction.

## Demo Steps

1. Show the simulated bus stop display.
2. Show the large accessibility button.
3. Press **Press for audio**.
4. Let the announcement play.
5. Show the spoken announcement text.
6. Show the interaction log.
7. Show the prototype metrics.
8. Open `/docs` and briefly show the API.

## Short Closing Statement

The prototype proves the main concept: structured transport data can be converted into accessible spoken bus arrival information when a visually impaired passenger presses a button.
