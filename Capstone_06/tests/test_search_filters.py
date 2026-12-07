from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.database import Base
from app.dependencies import get_device_service
from app.main import app
from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


def test_search_and_filters_combine_without_changing_summary() -> None:
    service = DeviceService(InMemoryDeviceRepository())
    for device_id, name, device_type, ip, status in [
        ("RTR-601", "Chennai Core Router", "router", "192.168.60.1", "online"),
        ("SWT-602", "Chennai Access Switch", "switch", "192.168.60.2", "offline"),
        ("RTR-603", "Bengaluru Edge Router", "router", "192.168.60.3", "offline"),
    ]:
        device = DeviceCreate(
            device_id=device_id,
            name=name,
            device_type=device_type,
            ip_address=ip,
            status=status,
        )
        service.register_device(device)

    app.dependency_overrides[get_device_service] = lambda: service
    try:
        with TestClient(app) as client:
            filtered = client.get(
                "/devices",
                params={"search": "Chennai", "status": "offline", "device_type": "switch"},
            )
            summary = client.get("/devices/summary")
    finally:
        app.dependency_overrides.clear()

    assert filtered.status_code == 200
    assert [row["device_id"] for row in filtered.json()] == ["SWT-602"]
    assert summary.json() == {
        "total_devices": 3,
        "online_count": 1,
        "offline_count": 2,
        "device_types": ["router", "switch"],
    }


def test_pagination_validation_and_offset_default_page_size() -> None:
    service = DeviceService(InMemoryDeviceRepository())
    for index in range(55):
        service.register_device(
            DeviceCreate(
                device_id=f"TST-{index:03d}",
                name=f"Test Device {index}",
                device_type="server",
                ip_address=f"192.168.100.{index % 255}",
                status="online",
            )
        )
    app.dependency_overrides[get_device_service] = lambda: service
    try:
        with TestClient(app) as client:
            too_many = client.get("/devices", params={"limit": 101})
            negative_offset = client.get("/devices", params={"offset": -1})
            offset_only = client.get("/devices", params={"offset": 5})
    finally:
        app.dependency_overrides.clear()

    assert too_many.status_code == 422
    assert negative_offset.status_code == 422
    assert len(offset_only.json()) == 50


def test_sqlite_search_filters_are_composed(tmp_path) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'filters.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        repository = SQLAlchemyDeviceRepository(session)
        for device_id, name, device_type, ip, status in [
            ("RTR-611", "Chennai Router", "router", "192.168.61.1", "online"),
            ("SWT-612", "Chennai Switch", "switch", "192.168.61.2", "offline"),
            ("SWT-613", "Bengaluru Switch", "switch", "192.168.61.3", "offline"),
        ]:
            repository.add_device(
                DeviceCreate(
                    device_id=device_id,
                    name=name,
                    device_type=device_type,
                    ip_address=ip,
                    status=status,
                )
            )
        session.commit()
        result = repository.list_devices("Chennai", "offline", "switch")
        assert [device.device_id for device in result] == ["SWT-612"]
    engine.dispose()