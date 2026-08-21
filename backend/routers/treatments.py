"""
Treatment API Routes
"""

from fastapi import APIRouter, HTTPException
from backend.services import PatientService

router = APIRouter()


@router.get("/{patient_id}")
async def get_treatments(patient_id: str):
    """Get treatment recommendations for a patient."""
    service = PatientService.get_instance()
    patient = service.get_patient(patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    treatment = service.get_treatment(patient_id)

    if not treatment:
        raise HTTPException(status_code=404, detail="No treatment recommendations available")

    return treatment
