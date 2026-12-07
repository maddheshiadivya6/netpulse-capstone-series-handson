# NetPulse Capstone 4

A layered FastAPI device-monitoring API backed by SQLAlchemy and SQLite, with structured JSON request tracing. Capstones 1–3 are retained: domain validation, transition alerts, summaries, and a simulated async probe.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the API contract.

## Verify

```bash
python -m pytest -q
```

Each request gets an `X-Request-ID` (supplied or generated), echoed in its response and merged into route/service log events. A supplied ID is accepted only when it contains 1–64 letters, numbers, underscores, or hyphens; invalid values receive a UUID hex ID. `request_id` correlates one HTTP request; `device_id` identifies a network device.

Use INFO for normal workflow events, WARNING for handled 404/409 domain errors, and ERROR for unexpected exceptions. Never log request bodies or credentials. Exact sensitive keys (`password`, `token`, `api_key`, `authorization`, `secret`) are masked with `***` as a last-resort safety net.

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports async endpoints such as the simulated probe. Synchronous SQLAlchemy database calls should run in sync routes in this small lab; blocking those calls inside async routes would block the event loop. WSGI is the older synchronous interface used by WSGI servers and applications.