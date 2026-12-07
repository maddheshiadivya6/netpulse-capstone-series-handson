from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.logging_config import configure_logging

configure_logging()

from app.db.database import Base, engine
from app.db import models as database_models
from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError


app = FastAPI(title="NetPulse", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "X-Request-ID"],
)
app.include_router(router)


@app.on_event("startup")
def create_database_tables() -> None:
    Base.metadata.create_all(bind=engine)


@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_device_handler(request: Request, exc: DeviceAlreadyExistsError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": f"Device {exc} already exists"})


@app.exception_handler(DeviceNotFoundError)
async def missing_device_handler(request: Request, exc: DeviceNotFoundError) -> JSONResponse:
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

    request_id = request.headers.get("X-Request-ID") or str(uuid4())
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