# Capstone 1 Evidence

## Executable verification

Command: `python -m pytest -q`

Result: `5 passed in 0.09s`

Command: `python -m uvicorn app.main:app --reload`

Result: application started successfully on port 8001.

Verified endpoint: `GET /health` returned HTTP 200.

## Visual evidence

- `evidence_swagger.png`: live Swagger UI showing NetPulse endpoints.

## Manual Swagger checklist

- POST /devices registration returns HTTP 201.
- Repeat/repeated offline status changes create exactly one alert.
- Initial offline registration creates no alert.
- Duplicate registration returns HTTP 409.
- Unknown device lookup returns HTTP 404.
