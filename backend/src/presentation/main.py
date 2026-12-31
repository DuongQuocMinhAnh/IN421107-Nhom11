from fastapi import FastAPI

app = FastAPI(
    title="ClinicHub API",
    description="REST API for ClinicHub Appointment & Medical Record System",
    version="0.1.0",
)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}

from src.presentation.routers import patients_router, slots_router

app.include_router(patients_router.router)
app.include_router(slots_router.router)