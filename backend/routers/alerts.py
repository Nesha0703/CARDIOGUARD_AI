"""
Alert API Routes
"""

from fastapi import APIRouter, HTTPException
from backend.schemas import AlertAcknowledgeRequest
from backend.services import PatientService

router = APIRouter()


@router.get("/")
async def get_all_alerts(priority: str = None, category: str = None):
    """Get all active alerts with optional filters."""
    service = PatientService.get_instance()
    alerts = service.get_alerts()

    if priority:
        alerts = [a for a in alerts if a["priority"] == priority]

    if category:
        alerts = [a for a in alerts if a.get("category") == category]

    return {"alerts": alerts, "total": len(alerts)}


@router.get("/patient/{patient_id}")
async def get_patient_alerts(patient_id: str):
    """Get alerts for a specific patient."""
    service = PatientService.get_instance()
    patient = service.get_patient(patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    alerts = service.get_alerts(patient_id)
    return {"patient_id": patient_id, "alerts": alerts, "total": len(alerts)}


@router.put("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, request: AlertAcknowledgeRequest = None):
    """Acknowledge an alert."""
    service = PatientService.get_instance()
    success = service.acknowledge_alert(alert_id)

    if not success:
        raise HTTPException(status_code=404, detail=f"Alert {alert_id} not found")

    return {"message": f"Alert {alert_id} acknowledged", "acknowledged": True}
