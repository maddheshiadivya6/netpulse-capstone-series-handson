# NetPulse Capstone 5

A seeded FastAPI + SQLite inventory API with a React/Vite dashboard. Backend architecture, async probe, offline alerts, and structured request tracing from capstones 1–4 are retained.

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

Run `python scripts/seed_devices.py` to add the exact 15 brief sample devices without overwriting existing records. Use stable name/IP matching for repeat runs; inserted/skipped/current-total counts are printed. Start the API with `python -m uvicorn app.main:app --reload`; in another terminal run `cd frontend && npm install && npm run dev`. The dashboard reads live inventory and summary data from the API.