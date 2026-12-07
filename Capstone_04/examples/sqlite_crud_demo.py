from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import DeviceRow


with TemporaryDirectory() as directory:
    engine = create_engine(f"sqlite:///{Path(directory) / 'crud-demo.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        device = DeviceRow(
            device_id="DEMO-001",
            name="Temporary Demo Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online",
        )
        session.add(device)
        session.commit()
        session.delete(device)
        session.commit()
    engine.dispose()
    print("Created and deleted DEMO-001 in a temporary SQLite database")