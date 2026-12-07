# Capstone 8 Evidence

## Executable verification

Commands:

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test devices`

Results:

- Django system check: no issues.
- Migration check: no changes detected.
- Tests: 6 tests passed.

## Seed verification

- First seed run on a fresh database: 15 devices created.
- Second seed run: 0 new devices; 15 existing.
- Fresh dashboard totals: 15 total, 11 online, 4 offline, 5 locations.

## Live evidence

- Dashboard screenshot: `/` showed 15 / 11 / 4 / 5.
- Inventory screenshot: combined search/type/status filtering returned Chennai + Router + Online records.
- Add Device link reverses to the Django Admin add-device URL.

## Visual evidence

- `evidence_dashboard.png`: live Django overview dashboard.
- `evidence_inventory.png`: live filtered Django inventory table.

## Submission checklist

- Django Admin is configured with list display, search, type/status filters, and device ID ordering.
- MTV flow is browser -> URL -> view -> ORM -> SQLite -> template -> browser.
- Seed preserves existing learner records with `get_or_create`.
- No FastAPI, React, DRF, Docker, or prior SQLite database integration is used.
