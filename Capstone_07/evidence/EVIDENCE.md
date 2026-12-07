# Capstone 7 Evidence

## Executable verification

Backend command: `python -m pytest -q`

Result: `13 passed, 3 non-blocking framework warnings`

Frontend command: `npm run build`

Result: successful Vite production build.

## Seed verification

Exact seed script run: inserted 15 sample devices on the first run.

The repeated exact seed run inserted 0 and skipped 15.

## Live analytics verification

Live `GET /analytics/devices` result:

- 15 total devices
- 11 online devices
- 4 offline devices
- 4 total alerts
- 1 repeated-alert device: RTR-6002 / Branch-Router-02
- Latest alerts: SRV-6011, SWT-6006, and RTR-6002

## Demo alert verification

- A database backup was created before the first demo-alert write.
- Four clearly marked `[DEMO] Capstone 7` alert records were created.
- A repeated seed run created 0 additional marked alerts.
- `--remove` is limited to marked demo alerts and preserves learner alerts.

## Visual evidence

- `evidence_dashboard.png`: live React dashboard showing inventory and analytics.
- `evidence_swagger.png`: live Swagger UI showing `/analytics/devices`.

## Submission checklist

- COUNT, GROUP BY, JOIN, HAVING, ORDER BY, and latest-alert subquery are implemented.
- Devices with zero alerts remain visible through the left-join query.
- Frontend analytics use real API values only.
- No pagination UI or status editing was added.
