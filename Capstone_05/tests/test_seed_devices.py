from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import DeviceRow
from examples import seed_devices


def test_seed_devices_is_idempotent_and_preserves_existing_rows(tmp_path, monkeypatch) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'seed.db'}")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(seed_devices, "engine", engine)
    monkeypatch.setattr(seed_devices, "SessionLocal", session_factory)
    with session_factory() as session:
        session.add(
            DeviceRow(
                device_id="CUSTOM-501",
                name="Learner-owned device",
                device_type="server",
                ip_address="10.0.0.5",
                status="online",
            )
        )
        session.commit()

    assert seed_devices.seed_devices() == (15, 16)
    assert seed_devices.seed_devices() == (0, 16)
    with session_factory() as session:
        counts = dict(
            session.execute(
                select(DeviceRow.status, func.count()).where(DeviceRow.device_id != "CUSTOM-501").group_by(DeviceRow.status)
            ).all()
        )
        assert counts == {"offline": 4, "online": 11}
        assert session.get(DeviceRow, "CUSTOM-501").name == "Learner-owned device"
    engine.dispose()