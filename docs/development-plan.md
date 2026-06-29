# Development Plan

## Milestone 1: Structured Prototype Foundation

Objective: Build the runnable foundation for the simulated transport authority backend and Raspberry Pi client.

Why it is needed: This proves the core concept without real transport authority integration.

Tasks:

- Create SQLAlchemy models for stops, arrivals, announcements, button presses, usage logs, system errors, and device health.
- Build FastAPI endpoints for arrivals, button presses, device registration, health, logs, and metrics.
- Add simulated changing arrivals.
- Add baseline AI delay-risk prediction.
- Add Raspberry Pi client modules for button, LED, API calls, and speech.
- Add tests and CI.

Expected output: `python -m pytest` passes and the backend can return structured JSON.

How to verify:

```powershell
python -m pytest
uvicorn bus_stop_reader.api:app --reload
```

## Milestone 2: Database Quality and Migrations

Objective: Make the data layer more professional.

Tasks:

- Add Alembic migrations.
- Add seed scripts for demo bus stops.
- Add stronger uniqueness constraints where needed.
- Add ER diagram to dissertation documentation.

Common mistakes:

- Letting SQLite-only behavior leak into the design.
- Skipping indexes on query-heavy columns.

## Milestone 3: Raspberry Pi Hardware Verification

Objective: Prove the physical interaction works on Raspberry Pi 5.

Tasks:

- Wire button to GPIO 17 and ground.
- Wire status LED to GPIO 27 through a resistor.
- Test `gpiozero` button events.
- Test speaker output and speech rate.
- Record hardware test evidence.

Expected output: Pressing the physical button triggers a spoken announcement.

## Milestone 4: Accessibility Evaluation

Objective: Validate that the prototype is usable for visually impaired passengers.

Tasks:

- Tune volume and speech speed.
- Add repeat-announcement behavior.
- Define error announcements.
- Create user acceptance test scenarios.
- Document accessibility considerations.

## Milestone 5: AI Improvement

Objective: Replace or compare the baseline delay-risk estimator with a simple trained model.

Tasks:

- Generate historical simulated arrival records.
- Train a small classifier or regressor.
- Compare baseline vs trained model.
- Document features, limitations, and evaluation metrics.

## Milestone 6: Final Dissertation Packaging

Objective: Prepare the project for assessment.

Tasks:

- Finalize installation guide.
- Add screenshots/API examples.
- Add test report.
- Add architecture, sequence, deployment, and ER diagrams.
- Record demo video or lab evidence.

Do not move to the next milestone until the current milestone has been tested and documented.
