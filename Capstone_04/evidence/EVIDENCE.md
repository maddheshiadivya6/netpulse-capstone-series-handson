# Capstone 4 Evidence

## Executable verification

Command: `python -m pytest -q`

Result: `12 passed, 3 non-blocking framework warnings`

## Visual and live evidence

- `evidence_swagger.png`: live Swagger UI.
- A supplied safe header `X-Request-ID: lab-trace-401` was returned by `GET /health`.
- Invalid and missing request IDs were replaced with generated UUID hexadecimal IDs.

## Manual tracing checklist

- Device status change and offline alert events share the same request ID.
- `request_completed` includes method, path, status code, and duration.
- Handled 404/409 errors emit exactly one safe WARNING event.
- Sensitive fake token values are masked as `***`.
- No request body or real secret is logged.
