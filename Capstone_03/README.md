# NetPulse Capstone 3

A layered FastAPI device-monitoring API backed by SQLAlchemy and SQLite. Capstones 1–2 are retained: domain validation, transition alerts, summaries, and a simulated async probe.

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

The service owns business rules; a SQLAlchemy repository implements the same `DeviceRepository` protocol. A function-scoped request session commits on success, rolls back on exceptions, and closes in all cases. The local `netpulse.db` is created at startup and is ignored by Git.

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports asynchronous endpoints such as the simulated probe. Synchronous SQLAlchemy operations run in sync routes in this beginner lab to avoid blocking an async event loop; explicitly documenting this trade-off is preferable to pretending async database code is used. WSGI is the older synchronous application interface used by synchronous web servers/framework adapters.