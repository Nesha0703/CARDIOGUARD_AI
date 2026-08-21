"""
Patient API Routes
"""

from fastapi import APIRouter, HTTPException
from backend.services import PatientService

router = APIRouter()


@router.get("/")
async def list_patients(search: str = None, risk_filter: str = None):
    """List all patients with optional search and risk filter."""
    service = PatientService.get_instance()
    patients = service.get_all_patients()

    # Apply search filter
    if search:
        search_lower = search.lower()
        patients = [
            p for p in patients
            if search_lower in p["first_name"].lower()
            or search_lower in p["last_name"].lower()
            or search_lower in p["id"].lower()
        ]

    # Apply risk filter
    if risk_filter and risk_filter != "all":
        patients = [p for p in patients if p.get("risk_category") == risk_filter]

    return {"patients": patients, "total": len(patients)}


@router.get("/{patient_id}")
async def get_patient(patient_id: str):
    """Get detailed patient record."""
    service = PatientService.get_instance()
    patient = service.get_patient(patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    # Include prediction data
    prediction = service.predict_patient(patient_id)
    stratification = service.get_stratification(patient_id)

    return {
        "patient": patient,
        "prediction": prediction,
        "stratification": stratification,
    }


@router.get("/{patient_id}/history")
async def get_patient_history(patient_id: str):
    """Get patient visit history."""
    service = PatientService.get_instance()
    patient = service.get_patient(patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    history = service.get_patient_history(patient_id)
    return {"patient_id": patient_id, "history": history}
