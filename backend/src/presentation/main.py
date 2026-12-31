"""FastAPI application entrypoint for ClinicHub API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.infrastructure.logging.logging_config import configure_logging
from src.presentation.exception_handlers import register_exception_handlers
from src.presentation.routers.appointment_router import router as appointment_router
from src.presentation.routers.auth_router import router as auth_router
from src.presentation.routers.doctor_router import router as doctor_router
from src.presentation.routers.patients_router import router as patients_router
from src.presentation.routers.records_router import router as records_router
from src.presentation.routers.slots_router import router as slots_router
from src.presentation.routers.statistics_router import router as statistics_router

configure_logging()

app = FastAPI(
    title="ClinicHub API",
    description="REST API for ClinicHub Appointment & Medical Record System",
    version="0.5.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(auth_router)
app.include_router(appointment_router)
app.include_router(patients_router)
app.include_router(slots_router)
app.include_router(doctor_router)
app.include_router(records_router)
app.include_router(statistics_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
