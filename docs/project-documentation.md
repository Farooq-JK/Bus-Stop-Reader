# Accessible Bus Stop Reader Prototype Documentation

## 1. Project Summary

The Accessible Bus Stop Reader is a software prototype designed to help visually impaired passengers access bus arrival information at bus stops.

At many bus stops, electronic displays show upcoming bus arrivals. A visually impaired passenger may not be able to read this display. This prototype solves that problem by providing an accessibility button. When the button is pressed, the system retrieves the latest bus arrival data and reads it aloud.

This prototype is designed for demonstration and dissertation purposes. It does not connect to a real transport authority. Instead, it simulates a transport authority backend and generates realistic bus arrival data.

## 2. Main Objective

The main objective is to demonstrate that a bus stop accessibility device can:

1. Receive structured bus arrival information.
2. Detect a user button press.
3. Generate a clear spoken announcement.
4. Log the interaction.
5. Present the system in a professional prototype interface.

## 3. Important Design Decision

The system does **not** use a camera or OCR.

This is intentional. A camera-based OCR approach would try to read the electronic display visually. That approach can fail because of glare, weather, distance, poor lighting, display refresh rate, or camera angle.

Instead, this prototype assumes the accessibility device can access the same structured data source that powers the electronic bus stop display.

Recommended architecture:

```text
Transport authority data source
        |
        +--> Electronic bus stop display
        |
        +--> Accessibility device backend/API
```

This is more reliable, easier to test, and closer to how a real transport system should be integrated.

## 4. What Is Working

The current application includes:

- FastAPI backend.
- Simulated transport authority data.
- Simulated electronic bus stop display.
- Large browser-based accessibility button.
- Spoken announcement using browser text-to-speech.
- Structured JSON API responses.
- SQLite development database.
- SQLAlchemy database models.
- Button press logging.
- Announcement logging.
- Usage metrics.
- Basic AI delay-risk estimator.
- API documentation through Swagger UI.
- Automated tests with Pytest.
- Linting with Ruff.
- Docker files for backend containerisation.

## 5. What Is Simulated

The following parts are simulated:

| Real-World Component | Prototype Simulation |
| --- | --- |
| Transport authority system | FastAPI backend with generated bus arrivals |
| Electronic bus stop display | Browser display panel |
| Raspberry Pi device | Browser accessibility device panel |
| Physical push button | Large on-screen button |
| Speaker | Browser speech synthesis |
| Live bus arrival feed | Simulated changing arrival data |

This is acceptable for a university prototype because the purpose is to demonstrate the concept and architecture, not to deploy a real transport system.

## 6. User Workflow

The user workflow is:

```text
1. Passenger arrives at bus stop.
2. Bus arrival data is visible on the electronic display.
3. Passenger presses the accessibility button.
4. System retrieves current arrival data.
5. System generates a natural speech announcement.
6. Announcement is spoken aloud.
7. Button press and announcement are logged.
```

In the browser prototype, this is demonstrated by opening:

```text
http://127.0.0.1:8010/demo
```

Then pressing:

```text
Press for audio
```

## 7. System Architecture

```text
+-----------------------------+
| Browser Prototype Demo      |
| - bus display               |
| - accessibility button      |
| - spoken announcement       |
+--------------+--------------+
               |
               | HTTP request
               v
+-----------------------------+
| FastAPI Backend             |
| - REST endpoints            |
| - arrival simulator         |
| - announcement generation   |
| - AI delay-risk estimator   |
+--------------+--------------+
               |
               | SQLAlchemy
               v
+-----------------------------+
| SQLite Database             |
| - bus stops                 |
| - arrivals                  |
| - button presses            |
| - announcements             |
| - device health             |
| - errors and logs           |
+-----------------------------+
```

Future real hardware architecture:

```text
Physical button -> Raspberry Pi -> FastAPI backend -> Transport data -> Speaker
```

## 8. API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/demo` | Browser prototype interface |
| `GET` | `/docs` | Swagger API documentation |
| `GET` | `/health` | Backend health check |
| `GET` | `/bus-stops` | List available simulated bus stops |
| `GET` | `/stops/{stop_id}/arrivals` | Get structured arrival data for one stop |
| `POST` | `/button-presses` | Main accessibility button workflow |
| `POST` | `/devices` | Register or update a device |
| `POST` | `/device-health` | Store device health information |
| `POST` | `/usage-logs` | Store usage events |
| `GET` | `/metrics` | View prototype usage metrics |

## 9. Main Button Press API Example

Request:

```json
{
  "device_id": "lab-pi-001",
  "stop_id": "BEL-CITY-HALL"
}
```

Example result:

```json
{
  "press": {
    "device_id": "lab-pi-001",
    "stop_id": "BEL-CITY-HALL",
    "handled_successfully": true
  },
  "announcement": {
    "spoken_text": "The next buses from Belfast City Hall are: Bus 7A to City Centre arriving in 7 minutes..."
  },
  "arrivals": []
}
```

The real response includes full arrival records.

## 10. Database Design

The database stores the data needed to demonstrate the prototype workflow.

Main tables:

| Table | Purpose |
| --- | --- |
| `bus_stops` | Stores simulated bus stop information |
| `arrival_information` | Stores generated arrival records |
| `devices` | Stores device records |
| `button_presses` | Logs every accessibility button press |
| `announcements` | Logs generated spoken announcements |
| `usage_logs` | Stores general usage events |
| `system_errors` | Stores system errors |
| `device_health` | Stores device health reports |

Simple relationship view:

```text
bus_stops 1----* arrival_information
bus_stops 1----* button_presses
bus_stops 1----* announcements

devices 1----* button_presses
devices 1----* announcements
devices 1----* device_health
```

## 11. AI Component

The prototype includes a basic AI-style delay-risk estimator.

Purpose:

```text
Predict whether a bus arrival has low, medium, or high delay risk.
```

Current implementation:

- Uses route number.
- Uses delay minutes.
- Uses time of day.
- Produces `low`, `medium`, or `high`.

Why this is suitable for the prototype:

- It is easy to explain.
- It fits the transport domain.
- It can later be replaced by a trained machine learning model.
- It satisfies the need for an AI-related component without making the project unrealistic.

Future improvement:

```text
Train a model using historical arrivals, route, time of day, day of week, and delay records.
```

## 12. Accessibility Considerations

The prototype prioritises accessibility through:

- Large button interaction.
- Spoken bus announcements.
- Repeat audio button.
- High contrast bus display.
- Simple language in announcements.
- Clear status messages.
- Keyboard-accessible HTML buttons.
- Speech rate control.

Example announcement:

```text
The next buses from Belfast City Hall are:
Bus 7A to City Centre arriving in 7 minutes.
Bus 12 to Falls Road arriving in 8 minutes.
Bus 4A to Queen's University arriving in 12 minutes.
```

## 13. Security Considerations

This is a prototype, so security is intentionally lightweight.

Implemented or designed security features:

- Optional API key header.
- Environment-variable configuration.
- Pydantic request validation.
- Error handling through FastAPI.
- No real passenger data is stored.

Production improvements would include:

- HTTPS.
- Device-specific credentials.
- Rate limiting.
- Central monitoring.
- Stronger authentication.
- Real secrets management.
- Database backups.

## 14. Testing

The project includes automated tests for:

- API endpoints.
- Arrival simulation.
- Announcement generation.
- AI delay-risk estimation.
- Demo page availability.

Run tests:

```powershell
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m pytest
```

Run linting:

```powershell
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m ruff check bus_stop_reader tests
```

Current expected result:

```text
9 passed
All checks passed
```

## 15. How To Run The Prototype

Start the backend:

```powershell
cd "C:\Users\faroo\OneDrive\Documents\New project\bus-stop_reader"
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m uvicorn bus_stop_reader.api:app --host 127.0.0.1 --port 8010
```

Open the demo:

```text
http://127.0.0.1:8010/demo
```

Open the API documentation:

```text
http://127.0.0.1:8010/docs
```

## 16. Demonstration Script

Use this script when presenting the prototype:

1. Open the demo page.
2. Explain that the left panel represents the electronic bus stop display.
3. Explain that the right panel represents the accessibility device.
4. Point out that the system uses structured data, not OCR.
5. Press **Press for audio**.
6. Let the browser read the announcement aloud.
7. Show that the interaction log updates.
8. Show that the metrics update.
9. Open `/docs` to show the API endpoints.

Short explanation:

```text
This prototype shows how a visually impaired passenger can press an accessibility button at a bus stop and hear the next bus arrivals. The system simulates the same structured data feed that powers the electronic bus stop display, converts that data into speech, and logs the interaction.
```

## 17. Hardware Position

No physical hardware is required for the current prototype demonstration.

The browser simulates:

- Raspberry Pi.
- Button.
- Speaker.
- Bus stop display.

If physical hardware is later added, recommended components are:

- Raspberry Pi 5.
- Large push button.
- USB or 3.5 mm speaker.
- Status LED.
- Jumper wires.
- Resistor for LED.
- Power supply.
- Enclosure.

The software is already structured so a Raspberry Pi client can call the same backend API.

## 18. Limitations

The prototype has these limitations:

- It does not connect to a real transport authority.
- It does not use real bus arrival data.
- It does not include physical Raspberry Pi hardware.
- Browser speech is used instead of a real speaker.
- The AI component is a simple baseline, not a trained model.
- The database uses SQLite for local development.

These limitations are acceptable for a prototype because the goal is to prove the concept.

## 19. Future Work

Possible future improvements:

- Connect to a real transport authority API.
- Deploy the Raspberry Pi client on actual hardware.
- Add physical push button and speaker.
- Replace the baseline AI estimator with a trained ML model.
- Add multilingual announcements.
- Add admin controls for bus stop configuration.
- Add stronger monitoring and alerting.
- Add production PostgreSQL deployment.

## 20. Conclusion

The application is complete enough for a working software prototype.

It demonstrates the core idea:

```text
A visually impaired passenger presses a button and hears the bus arrivals aloud.
```

The prototype is suitable for demonstration because it includes the main software workflow, simulated external systems, API design, database logging, speech output, accessibility considerations, and test coverage.
