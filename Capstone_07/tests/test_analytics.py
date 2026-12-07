from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.dependencies import get_analytics_repository
from app.db.database import Base
from app.db.models import AlertRow, DeviceRow
from app.main import app
from app.repositories.analytics_repository import AnalyticsRepository


@pytest.fixture
def session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'analytics.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as value:
        yield value
    engine.dispose()


def add_device(session: Session, device_id: str, status: str) -> None:
    session.add(
        DeviceRow(
            device_id=device_id,
            name=f"{device_id} test device",
            device_type="router",
            ip_address="192.168.70.1" if device_id == "RTR-A" else "192.168.70.2",
            status=status,
        )
    )


def add_alert(session: Session, device_id: str, message: str) -> None:
    session.add(
        AlertRow(
            device_id=device_id,
            message=message,
            timestamp=datetime.now(timezone.utc),
        )
    )


def test_analytics_counts_joins_repeats_and_latest_alerts(session: Session) -> None:
    add_device(session, "RTR-A", "offline")
    add_device(session, "RTR-B", "online")
    add_alert(session, "RTR-A", "first")
    add_alert(session, "RTR-A", "latest")
    session.commit()

    result = AnalyticsRepository(session).get_device_analytics()
    assert (result.total_devices, result.online_devices, result.offline_devices) == (2, 1, 1)
    assert {(row.device_type, row.status, row.count) for row in result.devices_by_type_status} == {
        ("router", "offline", 1),
        ("router", "online", 1),
    }
    assert result.total_alerts == 2
    assert [row.alert_count for row in result.alert_counts_per_device] == [2, 0]
    assert [row.device_id for row in result.repeated_alert_devices] == ["RTR-A"]
    assert result.latest_alerts[0].message == "latest"


def test_empty_analytics_results_are_valid(session: Session) -> None:
    result = AnalyticsRepository(session).get_device_analytics()
    assert result.total_devices == result.total_alerts == 0
    assert result.devices_by_type_status == []
    assert result.alert_counts_per_device == []
    assert result.repeated_alert_devices == []
    assert result.latest_alerts == []


def test_analytics_endpoint_returns_repository_response(session: Session) -> None:
    add_device(session, "RTR-API", "online")
    session.commit()
    app.dependency_overrides[get_analytics_repository] = lambda: AnalyticsRepository(session)
    try:
        with TestClient(app) as client:
            response = client.get("/analytics/devices")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["total_devices"] == 1
    assert response.json()["alert_counts_per_device"] == [
        {"device_id": "RTR-API", "name": "RTR-API test device", "alert_count": 0}
    ]