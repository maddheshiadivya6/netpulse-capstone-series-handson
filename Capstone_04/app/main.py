from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import re
from uuid import uuid4
import structlog

from app.logging_config import configure_logging

configure_logging()

from app.db.database import Base, engine
from app.db import models as database_models
from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError


app = FastAPI(title="NetPulse", version="1.0.0")
app.include_router(router)


@app.on_event("startup")
def create_database_tables() -> None:
    Base.metadata.create_all(bind=engine)


@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_device_handler(request: Request, exc: DeviceAlreadyExistsError) -> JSONResponse:
    structlog.get_logger(__name__).warning(
        "handled_domain_error", error_type="DeviceAlreadyExistsError", status_code=409, device_id=str(exc)
    )
    return JSONResponse(status_code=409, content={"detail": f"Device {exc} already exists"})


@app.exception_handler(DeviceNotFoundError)
async def missing_device_handler(request: Request, exc: DeviceNotFoundError) -> JSONResponse:
    structlog.get_logger(__name__).warning(
        "handled_domain_error", error_type="DeviceNotFoundError", status_code=404, device_id=str(exc)
    )
    return JSONResponse(status_code=404, content={"detail": f"Device {exc} was not found"})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.middleware("http")
async def request_tracing_middleware(request: Request, call_next):
    import time
    from uuid import uuid4

    import structlog
    from structlog.contextvars import bind_contextvars, clear_contextvars

    supplied_request_id = request.headers.get("X-Request-ID", "")
    request_id = supplied_request_id if re.fullmatch(r"[A-Za-z0-9_-]{1,64}", supplied_request_id) else uuid4().hex
    clear_contextvars()
    bind_contextvars(request_id=request_id)
    request.state.request_id = request_id
    logger = structlog.get_logger(__name__)
    started = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception:
        logger.exception("request_failed", method=request.method, path=request.url.path)
        raise
    finally:
        logger.info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=status_code,
            duration_ms=round((time.perf_counter() - started) * 1000, 2),
        )
        clear_contextvars()