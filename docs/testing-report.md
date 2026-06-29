# Testing Report

## Test Environment

The prototype was tested locally on Windows using the bundled Python runtime.

Backend URL:

```text
http://127.0.0.1:8010
```

## Automated Tests

Command:

```powershell
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m pytest
```

Expected result:

```text
9 passed
```

## Linting

Command:

```powershell
& "C:\Users\faroo\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m ruff check bus_stop_reader tests
```

Expected result:

```text
All checks passed
```

## Test Coverage Summary

| Area | Test File | Purpose |
| --- | --- | --- |
| API | `tests/test_api.py` | Checks arrivals endpoint, button press endpoint, and demo page |
| Announcement | `tests/test_announcement.py` | Checks spoken announcement generation |
| AI | `tests/test_ai.py` | Checks delay-risk estimator |
| Simulator | `tests/test_simulator.py` | Checks simulated arrival generation |

## Manual Test Cases

| Test | Steps | Expected Result |
| --- | --- | --- |
| Open demo | Go to `/demo` | Demo page loads |
| Refresh arrivals | Click **Refresh display** | Bus display updates |
| Press accessibility button | Click **Press for audio** | Announcement is spoken |
| Repeat audio | Click **Repeat audio** | Last announcement is spoken again |
| API docs | Go to `/docs` | Swagger UI loads |
| Arrivals API | Open `/stops/BEL-CITY-HALL/arrivals` | JSON arrival data is returned |

## Acceptance Test

The main acceptance test is:

```text
When the accessibility button is pressed, the system should announce upcoming bus arrivals clearly within a few seconds.
```

Current result:

```text
Passed
```
