import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select

from app.db.database import Base, SessionLocal, engine
from app.db.models import AlertRow, DeviceRow


DEMO_PREFIX = "[DEMO] Capstone 7"


def main() -> None:
    parser = argparse.ArgumentParser(description="Add or remove marked NetPulse demo alerts")
    parser.add_argument("--remove", action="store_true", help="Remove only marked demo alerts")
    args = parser.parse_args()
    database_path = Path("netpulse.db")
    if not database_path.exists():
        raise SystemExit("No netpulse.db found. Start the API or seed devices first; no database was created.")

    backup_path = database_path.with_name(
        f"netpulse.backup-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.db"
    )
    with sqlite3.connect(database_path) as source, sqlite3.connect(backup_path) as backup:
        source.backup(backup)
    print(f"Database backup: {backup_path}")

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        if args.remove:
            removed = session.query(AlertRow).filter(AlertRow.message.like(f"{DEMO_PREFIX}%")).delete()
            session.commit()
            print(f"Removed {removed} marked demo alerts")
            return

        repeated_device = session.scalar(select(DeviceRow).where(DeviceRow.name == "Branch-Router-02"))
        if repeated_device is None:
            repeated_device = session.get(DeviceRow, "RTR-103")
        if repeated_device is None:
            raise SystemExit("Branch-Router-02 or an existing RTR-103 is missing. Seed or register devices before creating demo alerts.")
        existing_messages = set(
            session.scalars(select(AlertRow.message).where(AlertRow.message.like(f"{DEMO_PREFIX}%")))
        )
        created = 0
        for suffix, message in [
            ("repeat-1", f"{DEMO_PREFIX} repeat-1: latency threshold exceeded"),
            ("repeat-2", f"{DEMO_PREFIX} repeat-2: packet loss detected"),
            ("switch-1", f"{DEMO_PREFIX} switch-1: port health check warning"),
            ("server-1", f"{DEMO_PREFIX} server-1: service response delayed"),
        ]:
            if message in existing_messages:
                continue
            target_id = repeated_device.device_id if suffix.startswith("repeat") else None
            if target_id is None:
                target_name = "Cisco-Edge-Switch-01" if suffix == "switch-1" else "App-Server-01"
                target = session.scalar(select(DeviceRow).where(DeviceRow.name == target_name))
                target_id = target.device_id if target is not None else ("SWT-201" if suffix == "switch-1" else "SRV-301")
            if session.get(DeviceRow, target_id) is None:
                continue
            session.add(
                AlertRow(
                    device_id=target_id,
                    message=message,
                    timestamp=datetime.now(timezone.utc),
                )
            )
            created += 1
        session.commit()
        print(f"Created {created} marked alerts; demo alert rows now {session.query(AlertRow).filter(AlertRow.message.like(f'{DEMO_PREFIX}%')).count()}")


if __name__ == "__main__":
    main()