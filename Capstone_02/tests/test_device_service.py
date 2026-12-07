import asyncio

import pytest

from app.models import DeviceCreate, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService
from app.services.probe import simulate_device_probe


def make_service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def make_device(device_id: str = "RTR-101") -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.1.10",
    )


def test_offline_transition_creates_one_alert() -> None:
    service = make_service()
    service.register_device(make_device())

    service.update_status("RTR-101", StatusUpdate(status="offline"))
    service.update_status("RTR-101", StatusUpdate(status="offline"))

    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"


def test_duplicate_registration_and_missing_device_raise_domain_errors() -> None:
    service = make_service()
    service.register_device(make_device())

    with pytest.raises(DeviceAlreadyExistsError):
        service.register_device(make_device())
    with pytest.raises(DeviceNotFoundError):
        service.get_device("missing")


def test_device_requires_ipv4_address() -> None:
    with pytest.raises(ValueError):
        DeviceCreate(
            device_id="RTR-102",
            name="Bad address",
            device_type="router",
            ip_address="not-an-ip",
        )


def test_empty_summary_is_zeroed() -> None:
    summary = make_service().get_device_summary()
    assert summary.total_devices == 0
    assert summary.online_count == 0
    assert summary.offline_count == 0
    assert summary.device_types == []


def test_summary_counts_and_sorts_device_types() -> None:
    service = make_service()
    service.register_device(make_device("RTR-101"))
    service.register_device(
        DeviceCreate(
            device_id="SRV-301",
            name="Database Server",
            device_type="server",
            ip_address="192.168.1.30",
        )
    )
    service.update_status("SRV-301", StatusUpdate(status="offline"))

    summary = service.get_device_summary()
    assert summary.total_devices == 2
    assert summary.online_count == 1
    assert summary.offline_count == 1
    assert summary.device_types == ["router", "server"]


def test_probe_is_a_deterministic_simulation() -> None:
    result = asyncio.run(simulate_device_probe("RTR-101"))
    assert result == {"device_id": "RTR-101", "reachable": True, "simulated": True}