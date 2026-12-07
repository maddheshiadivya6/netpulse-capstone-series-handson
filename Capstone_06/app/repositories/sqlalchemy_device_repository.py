from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertResponse, DeviceResponse


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        row = self.session.get(DeviceRow, device.device_id)
        if row is None:
            row = DeviceRow(device_id=device.device_id)
            self.session.add(row)
        row.name = device.name
        row.device_type = device.device_type
        row.ip_address = device.ip_address
        row.status = device.status
        return device

    def get_device(self, device_id: str) -> DeviceResponse | None:
        row = self.session.get(DeviceRow, device_id)
        return self._to_device(row) if row is not None else None

    def update_status(self, device_id: str, status: str) -> DeviceResponse | None:
        row = self.session.get(DeviceRow, device_id)
        if row is None:
            return None
        row.status = status
        return self._to_device(row)

    def list_devices(
        self,
        search: str | None = None,
        status: str | None = None,
        device_type: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[DeviceResponse]:
        statement = select(DeviceRow)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            statement = statement.where(
                or_(
                    DeviceRow.name.ilike(pattern),
                    DeviceRow.device_id.ilike(pattern),
                    DeviceRow.ip_address.ilike(pattern),
                )
            )
        if status:
            statement = statement.where(DeviceRow.status == status)
        if device_type:
            statement = statement.where(DeviceRow.device_type == device_type)
        statement = statement.order_by(DeviceRow.device_id)
        if limit is None and offset:
            limit = 50
        if limit is not None:
            statement = statement.limit(limit)
        if offset:
            statement = statement.offset(offset)
        rows = self.session.scalars(statement).all()
        return [self._to_device(row) for row in rows]

    def save_alert(self, alert: AlertResponse) -> None:
        self.session.add(
            AlertRow(device_id=alert.device_id, message=alert.message, timestamp=alert.timestamp)
        )

    def list_alerts(self) -> list[AlertResponse]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [
            AlertResponse(device_id=row.device_id, message=row.message, timestamp=row.timestamp)
            for row in rows
        ]

    @staticmethod
    def _to_device(row: DeviceRow) -> DeviceResponse:
        return DeviceResponse(
            device_id=row.device_id,
            name=row.name,
            device_type=row.device_type,
            ip_address=row.ip_address,
            status=row.status,
        )