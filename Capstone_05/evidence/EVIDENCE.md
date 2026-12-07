# Capstone 5 Evidence

## Executable verification

Backend command: `python -m pytest -q`

Result: `10 passed, 3 non-blocking framework warnings`

Frontend command: `npm run build`

Result: successful Vite production build.

## Seed verification

Exact seed script run 1: `Inserted: 15; Skipped: 0; Current total: 15`

Exact seed script run 2: `Inserted: 0; Skipped: 15; Current total: 15`

## Live API verification

- `GET /devices`: HTTP 200 with the exact 15-device dataset.
- `GET /devices?status=offline`: HTTP 200 with offline-only rows.
- `GET /devices?limit=101`: HTTP 422.
- `GET /devices?offset=-1`: HTTP 422.

## Visual evidence

- `evidence_dashboard.png`: live React dashboard with inventory and summary cards.

## Submission checklist

- FastAPI Swagger available at `/docs`.
- React dashboard populated from live API data.
- Browser refresh reads SQLite-backed records.
- React search/filter controls are intentionally reserved for Capstone 6.
