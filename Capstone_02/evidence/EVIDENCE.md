# Capstone 2 Evidence

## Executable verification

Command: `python -m pytest -q`

Result: `6 passed in 0.29s`

## Visual evidence

- `evidence_swagger.png`: live Swagger UI showing the summary and probe endpoints.

## Live API verification

- `GET /devices/summary` returned a valid summary JSON response.
- `GET /devices/{device_id}/probe` is available for a registered device.
- The probe returns simulated reachability without changing device status or alerts.

## Manual checklist

- Duplicate device registration: HTTP 409.
- Missing device lookup: HTTP 404.
- Invalid status input: HTTP 422.
- Sequential/concurrent probe script: three results in each run.
- Restart Uvicorn: in-memory data resets.
