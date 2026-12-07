from sqlalchemy import and_, case, func, select, text
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import (
    DeviceAlertCount,
    DeviceAnalytics,
    DeviceTypeStatusCount,
    LatestAlert,
)


class AnalyticsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_device_analytics(self) -> DeviceAnalytics:
        totals = self.session.execute(
            select(
                func.count(DeviceRow.device_id),
                func.coalesce(func.sum(case((DeviceRow.status == "online", 1), else_=0)), 0),
                func.coalesce(func.sum(case((DeviceRow.status == "offline", 1), else_=0)), 0),
            ).where(and_(DeviceRow.status.in_(["online", "offline"])))
        ).one()
        grouped = self.session.execute(
            select(DeviceRow.device_type, DeviceRow.status, func.count(DeviceRow.device_id))
            .group_by(DeviceRow.device_type, DeviceRow.status)
            .order_by(DeviceRow.device_type, DeviceRow.status)
        ).all()
        alert_counts_rows = self.session.execute(
            select(DeviceRow.device_id, DeviceRow.name, func.count(AlertRow.id).label("alert_count"))
            .outerjoin(AlertRow, AlertRow.device_id == DeviceRow.device_id)
            .group_by(DeviceRow.device_id, DeviceRow.name)
            .order_by(DeviceRow.device_id)
        ).all()
        repeated_rows = self.session.execute(
            select(DeviceRow.device_id, DeviceRow.name, func.count(AlertRow.id).label("alert_count"))
            .join(AlertRow, AlertRow.device_id == DeviceRow.device_id)
            .group_by(DeviceRow.device_id, DeviceRow.name)
            .having(func.count(AlertRow.id) > 1)
            .order_by(func.count(AlertRow.id).desc(), DeviceRow.device_id)
        ).all()
        latest_alert_id = (
            select(AlertRow.id)
            .where(AlertRow.device_id == DeviceRow.device_id)
            .order_by(AlertRow.timestamp.desc(), AlertRow.id.desc())
            .limit(1)
            .correlate(DeviceRow)
            .scalar_subquery()
        )
        latest_rows = self.session.execute(
            select(AlertRow.device_id, DeviceRow.name, AlertRow.message, AlertRow.timestamp)
            .join(DeviceRow, DeviceRow.device_id == AlertRow.device_id)
            .where(AlertRow.id == latest_alert_id)
            .order_by(AlertRow.timestamp.desc(), AlertRow.id.desc())
            .limit(10)
        ).all()

        return DeviceAnalytics(
            total_devices=totals[0],
            online_devices=totals[1],
            offline_devices=totals[2],
            devices_by_type_status=[
                DeviceTypeStatusCount(device_type=row[0], status=row[1], count=row[2])
                for row in grouped
            ],
            total_alerts=self.session.scalar(select(func.count(AlertRow.id))) or 0,
            alert_counts_per_device=[
                DeviceAlertCount(device_id=row[0], name=row[1], alert_count=row[2])
                for row in alert_counts_rows
            ],
            repeated_alert_devices=[
                DeviceAlertCount(device_id=row[0], name=row[1], alert_count=row[2])
                for row in repeated_rows
            ],
            latest_alerts=[
                LatestAlert(device_id=row[0], device_name=row[1], message=row[2], timestamp=row[3])
                for row in latest_rows
            ],
        )

    def explain_alert_count_query(self) -> list[str]:
        plan = self.session.execute(
            text(
                "EXPLAIN QUERY PLAN SELECT devices.device_id, COUNT(alerts.id) "
                "FROM devices LEFT JOIN alerts ON alerts.device_id = devices.device_id "
                "GROUP BY devices.device_id"
            )
        ).all()
        return [" ".join(str(value) for value in row) for row in plan]