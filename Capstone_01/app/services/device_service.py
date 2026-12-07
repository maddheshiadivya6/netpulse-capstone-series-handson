from app.events import create_offline_alert
from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: InMemoryDeviceRepository) -> None:
        self.repository = repository

    def register_device(self, device: DeviceCreate) -> DeviceResponse:
        if self.repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(device.device_id)
        return self.repository.add_device(DeviceResponse(**device.model_dump()))

    def list_devices(self) -> list[DeviceResponse]:
        return self.repository.list_devices()

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, update: StatusUpdate) -> DeviceResponse:
        device = self.get_device(device_id)
        if device.status != "offline" and update.status == "offline":
            create_offline_alert(self.repository, device_id)
        updated = self.repository.update_status(device_id, update.status)
        if updated is None:
            raise DeviceNotFoundError(device_id)
        return updated

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()