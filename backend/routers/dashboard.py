"""
Dashboard API Routes
Aggregate statistics and visualisation data.
"""

from fastapi import APIRouter
from backend.services import PatientService

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats():
    """Get aggregate dashboard statistics."""
    service = PatientService.get_instance()
    return service.get_dashboard_stats()


@router.get("/risk-distribution")
async def get_risk_distribution():
    """Get risk distribution across all patients."""
    service = PatientService.get_instance()
    stats = service.get_dashboard_stats()
    return {
        "distribution": stats["risk_distribution"],
        "total_patients": stats["total_patients"],
    }


@router.get("/model-performance")
async def get_model_performance():
    """Get model accuracy metrics for display."""
    service = PatientService.get_instance()
    return service.get_model_performance()
