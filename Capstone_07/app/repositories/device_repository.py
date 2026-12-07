from app.models import AlertResponse, DeviceResponse


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        self._devices[device.device_id] = device
        return device

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device is not None else None

    def update_status(self, device_id: str, status: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        if device is None:
            return None
        updated = device.model_copy(update={"status": status}, deep=True)
        self._devices[device_id] = updated
        return updated.model_copy(deep=True)

    def list_devices(
        self,
        search: str | None = None,
        status: str | None = None,
        device_type: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[DeviceResponse]:
        devices = list(self._devices.values())
        if search:
            term = search.casefold()
            devices = [
                device
                for device in devices
                if term in device.name.casefold()
                or term in device.device_id.casefold()
                or term in device.ip_address.casefold()
            ]
        if status:
            devices = [device for device in devices if device.status == status]
        if device_type:
            devices = [device for device in devices if device.device_type == device_type]
        devices = sorted(devices, key=lambda device: device.device_id)
        if limit is None and offset:
            limit = 50
        devices = devices[offset:] if offset else devices
        if limit is not None:
            devices = devices[:limit]
        return [device.model_copy(deep=True) for device in devices]

    def save_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert)

    def list_alerts(self) -> list[AlertResponse]:
        return list(self._alerts)