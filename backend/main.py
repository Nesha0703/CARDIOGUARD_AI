"""
CVD Prevention System - FastAPI Backend
Main application entry point with lifespan events.
"""

import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Add project root to path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.routers import patients, predictions, treatments, alerts, dashboard, auth
from backend.services import PatientService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: load ML model and patient data at startup."""
    print("=" * 60)
    print("CVD PREVENTION SYSTEM - Starting up...")
    print("=" * 60)

    # Initialize services
    service = PatientService.get_instance()
    service.initialize()

    print("[OK] Patient data loaded")
    print("[OK] ML model loaded")
    print("[OK] Alert engine initialized")
    print("=" * 60)
    print("System ready. Dashboard: http://localhost:8000")
    print("API docs: http://localhost:8000/docs")
    print("=" * 60)

    yield

    print("CVD Prevention System - Shutting down...")


app = FastAPI(
    title="CVD Prevention System",
    description="Cardiovascular Disease Prevention using Machine Learning",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(patients.router, prefix="/api/patients", tags=["Patients"])
app.include_router(predictions.router, prefix="/api/predict", tags=["Predictions"])
app.include_router(treatments.router, prefix="/api/treatments", tags=["Treatments"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])

# Serve frontend static files
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
    app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")
    if os.path.exists(os.path.join(FRONTEND_DIR, "assets")):
        app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")


@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the main dashboard."""
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    service = PatientService.get_instance()
    return {
        "status": "healthy",
        "model_loaded": service.predictor.model_loaded,
        "patients_loaded": len(service.patients),
        "version": "1.0.0",
    }
