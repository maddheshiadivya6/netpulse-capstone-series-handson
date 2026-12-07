# Capstone 6 Evidence

## Executable verification

Backend command: `python -m pytest -q`

Result: `12 passed, 3 non-blocking framework warnings`

Frontend command: `npm run build`

Result: successful Vite production build.

## Seed verification

- First exact seed run: inserted 15 devices.
- Second exact seed run: inserted 0 duplicates; skipped 15.

## Live registration verification

- `POST /devices` for `RTR-106` returned HTTP 201.
- Repeating the same registration returned HTTP 409.
- `GET /devices/summary` returned the updated full-inventory totals.

## Live filter verification

Request: `GET /devices?search=Chennai&status=online&device_type=router`

Result: HTTP 200 with matching Chennai, online router records.

## Visual evidence

- `evidence_dashboard.png`: live React dashboard with search, status/type filters, and Add Device controls.

## Submission checklist

- Combined search/status/type filtering is server-side.
- Clear Filters restores full inventory.
- Summary cards remain based on full inventory.
- No pagination controls or device status editing were added.
