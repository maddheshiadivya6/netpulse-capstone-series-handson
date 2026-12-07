from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import AlertRow, DeviceRow


@pytest.fixture
def session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as value:
        yield value
    engine.dispose()


def test_device_and_alert_commit_together(session: Session) -> None:
    session.add(
        DeviceRow(
            device_id="RTR-301",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.30.1",
            status="offline",
        )
    )
    session.add(
        AlertRow(
            device_id="RTR-301",
            message="Device RTR-301 went offline",
            timestamp=datetime.now(timezone.utc),
        )
    )
    session.commit()

    assert session.get(DeviceRow, "RTR-301").status == "offline"
    assert len(session.scalars(select(AlertRow)).all()) == 1


def test_rollback_discards_status_and_alert_changes(session: Session) -> None:
    session.add(
        DeviceRow(
            device_id="RTR-302",
            name="Rollback Router",
            device_type="router",
            ip_address="192.168.30.2",
            status="online",
        )
    )
    session.commit()

    session.get(DeviceRow, "RTR-302").status = "offline"
    session.add(
        AlertRow(
            device_id="RTR-302",
            message="staged alert",
            timestamp=datetime.now(timezone.utc),
        )
    )
    session.rollback()

    assert session.get(DeviceRow, "RTR-302").status == "online"
    assert session.scalars(select(AlertRow)).all() == []