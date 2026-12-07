from app.events import create_offline_alert
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary, StatusUpdate
from app.repositories.contracts import DeviceRepository
import structlog


logger = structlog.get_logger(__name__)


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register_device(self, device: DeviceCreate) -> DeviceResponse:
        logger.info("device_registration_requested", device_id=device.device_id)
        if self.repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(device.device_id)
        registered = self.repository.add_device(DeviceResponse(**device.model_dump()))
        logger.info("device_registered", device_id=registered.device_id)
        return registered

    def list_devices(
        self,
        search: str | None = None,
        status: str | None = None,
        device_type: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[DeviceResponse]:
        return self.repository.list_devices(search, status, device_type, limit, offset)

    def get_device_summary(self) -> DeviceSummary:
        devices = self.repository.list_devices()
        counts = {"online": 0, "offline": 0}
        device_types = set()
        for device in devices:
            counts[device.status] += 1
            device_types.add(device.device_type)
        return DeviceSummary(
            total_devices=len(devices),
            online_count=counts["online"],
            offline_count=counts["offline"],
            device_types=sorted(device_types),
        )

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, update: StatusUpdate) -> DeviceResponse:
        device = self.get_device(device_id)
        if device.status != "offline" and update.status == "offline":
            create_offline_alert(self.repository, device_id)
        updated = device.model_copy(update={"status": update.status})
        saved = self.repository.update_status(device_id, update.status)
        if saved is None:
            raise DeviceNotFoundError(device_id)
        logger.info("device_status_changed", device_id=device_id, status=saved.status)
        return saved

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()