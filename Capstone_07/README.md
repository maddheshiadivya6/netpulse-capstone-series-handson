# NetPulse Capstone 7

Adds SQL-backed device and alert analytics to the capstone 6 API/dashboard. Includes grouped device counts, left-joined per-device alert totals, repeated-alert HAVING results, latest alerts, and a correlated latest-alert subquery. Dashboard values come from `/analytics/devices`.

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

Run `python scripts/seed_devices.py` to add the exact 15 brief sample devices, or rerun it to verify inserted/skipped counts. `python -m examples.seed_devices` remains available only as a cumulative compatibility demo. `python -m examples.seed_demo_alerts` creates a backup and adds marked, repeatable demo alerts for existing devices; rerun with `--remove` to remove only those marked records. Start FastAPI and the React app as in earlier milestones. Analytics never mutates inventory or alerts.