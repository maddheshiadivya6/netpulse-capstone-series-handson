# Capstone 3 Evidence

## Executable verification

Command: `python -m pytest -q`

Result: `8 passed in 0.71s`

## Visual evidence

- `evidence_swagger.png`: live Swagger UI showing persistent NetPulse routes.

## Live endpoint verification

- `GET /health`: HTTP 200.
- `GET /devices`: live JSON response.
- `netpulse.db`: project-local SQLite database used for persistence.

## Manual checklist

- PostgreSQL, Alembic, authentication, Docker, and cloud database services are not used.
- Device status and offline alert commit in one SQLAlchemy transaction.
- Failed transactions roll back both staged changes.
- Temporary SQLite tests do not modify the live database.
- Restart Uvicorn and confirm persisted devices/alerts remain.
