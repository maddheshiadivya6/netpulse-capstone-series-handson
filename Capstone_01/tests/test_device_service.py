import pytest

from app.models import DeviceCreate, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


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


def test_registration_and_list_are_isolated() -> None:
    service = make_service()
    registered = service.register_device(make_device())
    assert registered.device_id == "RTR-101"
    assert [device.device_id for device in service.list_devices()] == ["RTR-101"]


def test_initial_offline_registration_creates_no_alert() -> None:
    service = make_service()
    service.register_device(make_device().model_copy(update={"status": "offline"}))
    assert service.list_alerts() == []


def test_device_requires_ipv4_address() -> None:
    with pytest.raises(ValueError):
        DeviceCreate(
            device_id="RTR-102",
            name="Bad address",
            device_type="router",
            ip_address="not-an-ip",
        )