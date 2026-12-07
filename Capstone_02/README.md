# NetPulse Capstone 2

Builds on capstone 1 with a structural repository protocol, a Python device summary, a deterministic async probe endpoint, and a sequential/concurrent I/O timing example. Storage remains in-memory.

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

Run the API with `python -m uvicorn app.main:app --reload`, the tests with `python -m pytest -q`, and the concurrency comparison with `python -m examples.async_probe_demo`.

Data remains available across requests but resets on Uvicorn restart because the repository is instance-level in-memory storage. This brief intentionally uses no SQLite or SQLAlchemy.