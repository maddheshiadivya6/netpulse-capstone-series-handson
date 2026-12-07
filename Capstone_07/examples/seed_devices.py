from app.db.database import Base, SessionLocal, engine
from app.db.models import DeviceRow


DEVICES = [
    ("RTR-101", "Chennai Core Router", "router", "192.168.60.11", "online"),
    ("RTR-102", "Bengaluru Edge Router", "router", "192.168.60.12", "online"),
    ("RTR-103", "Hyderabad Branch Router", "router", "192.168.60.13", "online"),
    ("RTR-104", "Coimbatore WAN Router", "router", "192.168.60.14", "online"),
    ("RTR-105", "Mumbai Backup Router", "router", "192.168.60.15", "offline"),
    ("SWT-201", "Chennai Access Switch", "switch", "10.20.60.21", "online"),
    ("SWT-202", "Bengaluru Distribution Switch", "switch", "10.20.60.22", "online"),
    ("SWT-203", "Hyderabad Floor Switch", "switch", "10.20.60.23", "online"),
    ("SWT-204", "Coimbatore Access Switch", "switch", "10.20.60.24", "online"),
    ("SWT-205", "Mumbai Core Switch", "switch", "10.20.60.25", "offline"),
    ("SRV-301", "Chennai Application Server", "server", "172.16.60.31", "online"),
    ("SRV-302", "Bengaluru Database Server", "server", "172.16.60.32", "online"),
    ("SRV-303", "Hyderabad DNS Server", "server", "172.16.60.33", "online"),
    ("SRV-304", "Coimbatore File Server", "server", "172.16.60.34", "offline"),
    ("SRV-305", "Mumbai Monitoring Server", "server", "172.16.60.35", "offline"),
]


def seed_devices() -> tuple[int, int]:
    Base.metadata.create_all(bind=engine)
    created = 0
    with SessionLocal() as session:
        for device_id, name, device_type, ip_address, status in DEVICES:
            if session.get(DeviceRow, device_id) is None:
                session.add(
                    DeviceRow(
                        device_id=device_id,
                        name=name,
                        device_type=device_type,
                        ip_address=ip_address,
                        status=status,
                    )
                )
                created += 1
        session.commit()
        total = session.query(DeviceRow).count()
    return created, total


if __name__ == "__main__":
    added, total_devices = seed_devices()
    print(f"Created {added}; existing {len(DEVICES) - added}; current total {total_devices}")