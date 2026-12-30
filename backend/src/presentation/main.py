"""FastAPI application entrypoint for ClinicHub API."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.presentation.routers.appointment_router import router as appointment_router
from src.presentation.routers.patients_router import router as patients_router
from src.presentation.routers.slots_router import router as slots_router
from src.presentation.routers.doctor_router import router as doctor_router
from src.presentation.routers.records_router import router as records_router

app = FastAPI(
    title="ClinicHub API",
    description="REST API for ClinicHub Appointment & Medical Record System",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(appointment_router)
app.include_router(patients_router)
app.include_router(slots_router)
app.include_router(doctor_router)
app.include_router(records_router)

@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
