from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_analytics_repository, get_device_service
from app.models import AlertResponse, DeviceAnalytics, DeviceCreate, DeviceResponse, DeviceSummary, DeviceStatus, DeviceType, StatusUpdate
from app.repositories.analytics_repository import AnalyticsRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe
import structlog


router = APIRouter()
logger = structlog.get_logger(__name__)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_device(
    device: DeviceCreate, service: DeviceService = Depends(get_device_service)
) -> DeviceResponse:
    return service.register_device(device)


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    search: str | None = Query(default=None),
    status_filter: DeviceStatus | None = Query(default=None, alias="status"),
    device_type: DeviceType | None = Query(default=None),
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: DeviceService = Depends(get_device_service),
) -> list[DeviceResponse]:
    return service.list_devices(search, status_filter, device_type, limit, offset)


@router.get("/devices/summary", response_model=DeviceSummary)
def get_device_summary(service: DeviceService = Depends(get_device_service)) -> DeviceSummary:
    return service.get_device_summary()


@router.get("/analytics/devices", response_model=DeviceAnalytics)
def get_device_analytics(
    repository: AnalyticsRepository = Depends(get_analytics_repository),
) -> DeviceAnalytics:
    return repository.get_device_analytics()


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: str, service: DeviceService = Depends(get_device_service)
) -> DeviceResponse:
    return service.get_device(device_id)


@router.get("/devices/{device_id}/probe")
async def probe_device(
    device_id: str, service: DeviceService = Depends(get_device_service)
) -> dict[str, str | bool]:
    service.get_device(device_id)
    return await simulate_device_probe(device_id)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_status(
    device_id: str,
    update: StatusUpdate,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    logger.info("device_status_change_requested", device_id=device_id, status=update.status)
    return service.update_status(device_id, update)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: DeviceService = Depends(get_device_service)) -> list[AlertResponse]:
    return service.list_alerts()