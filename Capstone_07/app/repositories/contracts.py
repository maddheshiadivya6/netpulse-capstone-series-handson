from typing import Protocol

from app.models import AlertResponse, DeviceResponse


class DeviceRepository(Protocol):
    def add_device(self, device: DeviceResponse) -> DeviceResponse: ...

    def update_status(self, device_id: str, status: str) -> DeviceResponse | None: ...

    def get_device(self, device_id: str) -> DeviceResponse | None: ...

    def list_devices(
        self,
        search: str | None = None,
        status: str | None = None,
        device_type: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[DeviceResponse]: ...

    def save_alert(self, alert: AlertResponse) -> None: ...

    def list_alerts(self) -> list[AlertResponse]: ...