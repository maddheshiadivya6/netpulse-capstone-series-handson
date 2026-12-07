from datetime import datetime, timezone

from app.models import AlertResponse
from app.repositories.device_repository import InMemoryDeviceRepository
import structlog


logger = structlog.get_logger(__name__)


def create_offline_alert(repository: InMemoryDeviceRepository, device_id: str) -> AlertResponse:
    alert = AlertResponse(
        device_id=device_id,
        message=f"Device {device_id} went offline",
        timestamp=datetime.now(timezone.utc),
    )
    repository.save_alert(alert)
    logger.info("offline_alert_created", device_id=device_id)
    return alert