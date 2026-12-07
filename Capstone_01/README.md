# NetPulse Capstone 1

A layered FastAPI device-monitoring API with validated IPv4 addresses, in-memory storage, and alerts on online-to-offline transitions.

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

The service owns business rules, the repository owns in-memory collections, and routes translate HTTP requests into service calls. An alert is stored once when a device first transitions offline.