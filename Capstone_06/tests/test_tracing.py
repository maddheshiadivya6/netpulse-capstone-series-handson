import json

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

    events = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert {event["request_id"] for event in events} == {"lab-trace-401"}
    assert {event["event"] for event in events} >= {"device_registered", "request_completed"}


def test_sensitive_log_fields_are_redacted() -> None:
    result = redact_sensitive_fields(None, "info", {"event": "test", "token": "secret-value"})
    assert result["token"] == "[REDACTED]"