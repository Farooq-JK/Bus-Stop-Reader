# Architecture

## Design Decision

The prototype uses structured JSON arrival data rather than OCR.

| Approach | Pros | Cons | Verdict |
| --- | --- | --- | --- |
| OCR from display camera | Demonstrates computer vision | Lighting, angle, privacy, parsing errors, extra hardware | Rejected |
| Structured API from backend | Matches modern transport systems, stable, testable | Requires API contract | Selected |
| Static local data | Easy demo | Weak integration story | Rejected except for tests |

## Component Diagram

```text
+-------------------+       +-----------------------+       +----------------------+
| Accessibility     | GPIO  | Raspberry Pi App      | HTTP  | FastAPI Backend      |
| Push Button + LED | ----> | service.py            | ----> | api.py               |
+-------------------+       | api_client.py         |       | simulator.py         |
                            | announcement playback |       | ai.py                |
                            +-----------+-----------+       +----------+-----------+
                                        |                              |
                                        v                              v
                                  USB Speaker                    SQL Database
```

## Sequence Diagram

```text
Passenger        Raspberry Pi          FastAPI API          Database
    | press button    |                    |                    |
    |---------------->|                    |                    |
    |                 | POST /button-presses                  |
    |                 |------------------->|                    |
    |                 |                    | store button press |
    |                 |                    |------------------->|
    |                 |                    | generate arrivals  |
    |                 |                    | create announcement|
    |                 | JSON announcement |                    |
    |                 |<-------------------|                    |
    | hears speech    | speak text         |                    |
```

## Database ER Diagram

```text
bus_stops 1----* arrival_information
bus_stops 1----* announcements
bus_stops 1----* button_presses

devices 1----* announcements
devices 1----* button_presses
devices 1----* device_health

usage_logs and system_errors store cross-cutting operational events.
```

Primary tables:

- `bus_stops(stop_id PK)`
- `arrival_information(arrival_id PK, stop_id FK)`
- `devices(device_id PK, stop_id FK nullable)`
- `button_presses(press_id PK, device_id FK, stop_id FK)`
- `announcements(announcement_id PK, device_id FK, stop_id FK)`
- `usage_logs(log_id PK)`
- `system_errors(error_id PK)`
- `device_health(health_id PK, device_id FK)`

Recommended indexes:

- `arrival_information.stop_id`
- `arrival_information.expected_arrival`
- `button_presses.device_id`
- `button_presses.pressed_at`
- `announcements.created_at`
- `system_errors.component`
- `device_health.device_id`

## AI Recommendation

| AI Feature | Feasibility | Dissertation Value | Risk |
| --- | --- | --- | --- |
| Delay prediction | High | Strong fit for transport data | Needs enough sample data for real model |
| Natural language generation | Medium | Could improve wording | Risk of unreliable announcements |
| Passenger usage prediction | Medium | Good analytics topic | Needs simulated usage data |
| Voice optimisation | Low | Accessibility value | Hard to evaluate rigorously |
| Anomaly detection | Medium | Useful operations feature | More abstract for users |

Recommendation: implement delay prediction. The current project includes a transparent baseline estimator in `bus_stop_reader/ai.py`. Later, replace it with a trained scikit-learn model using historical route, time, scheduled arrival, and weather/event features.

## Security

Prototype security is intentionally reasonable rather than overbuilt:

- Environment variables for configuration.
- Optional `X-API-Key` support.
- Pydantic input validation.
- HTTP error handling.
- No secrets committed to the repository.

Production improvements would include TLS, device-specific credentials, token rotation, rate limiting, monitoring, migrations, backups, and a managed PostgreSQL service.
