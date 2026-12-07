# NetPulse Capstone 6

Extends the capstone 5 dashboard with device registration and server-side search/status/type filtering. Filter parameters are combined by FastAPI/SQLAlchemy; dashboard totals continue to describe the full inventory. Pagination controls and device-status editing are intentionally excluded.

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

Run `python scripts/seed_devices.py` to add the exact 15 brief sample devices without overwriting existing records. The script reports inserted, skipped, and current-total counts. Start the API with `python -m uvicorn app.main:app --reload`; in another terminal run `cd frontend && npm install && npm run dev`. Registration persists through `POST /devices`; inventory filters are passed to `GET /devices` as query parameters.