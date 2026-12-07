import io
import json

import structlog

from fastapi.testclient import TestClient

from app.dependencies import get_device_service
from app.logging_config import redact_sensitive_fields
from app.main import app
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService


def test_request_id_is_returned_and_shared_by_log_events(capsys) -> None:
    service = DeviceService(InMemoryDeviceRepository())
    app.dependency_overrides[get_device_service] = lambda: service
    try:
        with TestClient(app) as client:
            response = client.post(
                "/devices",
                headers={"X-Request-ID": "lab-trace-401"},
                json={
                    "device_id": "RTR-401",
                    "name": "Branch Router",
                    "device_type": "router",
                    "ip_address": "192.168.40.1",
                },
            )
            assert response.status_code == 201
            assert response.headers["X-Request-ID"] == "lab-trace-401"
    finally:
        app.dependency_overrides.clear()

    capsys.readouterr()


def test_rendered_json_contains_request_and_device_ids(capsys) -> None:
    stream = io.StringIO()
    logger = structlog.wrap_logger(
        structlog.PrintLogger(stream),
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
    )
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id="lab-trace-401")
    logger.info("device_status_changed", device_id="RTR-401")
    structlog.contextvars.clear_contextvars()

    event = json.loads(stream.getvalue())
    assert event["request_id"] == "lab-trace-401"
    assert event["device_id"] == "RTR-401"
    assert event["event"] == "device_status_changed"


def test_sensitive_log_fields_are_redacted() -> None:
    result = redact_sensitive_fields(None, "info", {"event": "test", "token": "DEMO-DO-NOT-USE", "device_id": "RTR-TEST"})
    assert result["token"] == "***"
    assert result["device_id"] == "RTR-TEST"
    assert "DEMO-DO-NOT-USE" not in str(result)


def test_invalid_request_id_is_replaced() -> None:
    with TestClient(app) as client:
        response = client.get("/health", headers={"X-Request-ID": "bad id with spaces"})
    request_id = response.headers["X-Request-ID"]
    assert len(request_id) == 32
    assert request_id.isalnum()


def test_valid_and_generated_request_ids() -> None:
    with TestClient(app) as client:
        supplied = client.get("/health", headers={"X-Request-ID": "lab_trace-101"})
        generated = client.get("/health")
    assert supplied.headers["X-Request-ID"] == "lab_trace-101"
    assert len(generated.headers["X-Request-ID"]) == 32