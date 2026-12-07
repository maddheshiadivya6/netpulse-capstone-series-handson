import sys
from datetime import datetime, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import AlertRow, DeviceRow
from examples import seed_demo_alerts


def test_demo_alert_seed_is_repeatable_and_cleanup_is_scoped(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    engine = create_engine(f"sqlite:///{tmp_path / 'netpulse.db'}")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(seed_demo_alerts, "engine", engine)
    monkeypatch.setattr(seed_demo_alerts, "SessionLocal", session_factory)
    monkeypatch.setattr(sys, "argv", ["seed_demo_alerts"])

    with session_factory() as session:
        for device_id, device_type, ip in [
            ("RTR-103", "router", "192.168.10.3"),
            ("SWT-201", "switch", "192.168.10.4"),
            ("SRV-301", "server", "192.168.10.5"),
        ]:
            session.add(
                DeviceRow(
                    device_id=device_id,
                    name=f"{device_id} demo target",
                    device_type=device_type,
                    ip_address=ip,
                    status="online",
                )
            )
        session.add(
            AlertRow(
                device_id="RTR-103",
                message="existing learner alert",
                timestamp=datetime.now(timezone.utc),
            )
        )
        session.commit()

    seed_demo_alerts.main()
    seed_demo_alerts.main()
    with session_factory() as session:
        alerts = session.scalars(select(AlertRow)).all()
        assert len(alerts) == 5
        assert sum(row.message.startswith(seed_demo_alerts.DEMO_PREFIX) for row in alerts) == 4
    assert len(list(tmp_path.glob("netpulse.backup-*.db"))) == 2

    monkeypatch.setattr(sys, "argv", ["seed_demo_alerts", "--remove"])
    seed_demo_alerts.main()
    with session_factory() as session:
        alerts = session.scalars(select(AlertRow)).all()
        assert [row.message for row in alerts] == ["existing learner alert"]
    assert len(list(tmp_path.glob("netpulse.backup-*.db"))) == 3
    engine.dispose()