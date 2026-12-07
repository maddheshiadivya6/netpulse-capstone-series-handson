from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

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
    return JSONResponse(status_code=409, content={"detail": f"Device {exc} already exists"})


@app.exception_handler(DeviceNotFoundError)
async def missing_device_handler(request: Request, exc: DeviceNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": f"Device {exc} was not found"})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}