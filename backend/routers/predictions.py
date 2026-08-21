"""
Prediction API Routes
"""

from fastapi import APIRouter, HTTPException
from backend.schemas import PatientPredictionRequest
from backend.services import PatientService

router = APIRouter()


@router.post("/")
async def predict_cvd(request: PatientPredictionRequest):
    """Run CVD prediction with custom patient data."""
    service = PatientService.get_instance()
    result = service.predict_custom(request.model_dump())

    if "error" in result:
        raise HTTPException(status_code=503, detail=result["error"])

    return result


@router.get("/{patient_id}")
async def get_prediction(patient_id: str):
    """Get stored prediction for a patient."""
    service = PatientService.get_instance()
    patient = service.get_patient(patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    prediction = service.predict_patient(patient_id)
    stratification = service.get_stratification(patient_id)

    if not prediction:
        raise HTTPException(status_code=404, detail="No prediction available for this patient")

    return {
        "patient_id": patient_id,
        "prediction": prediction,
        "stratification": stratification,
    }


@router.get("/model/metrics")
async def get_model_metrics():
    """Get ML model performance metrics."""
    service = PatientService.get_instance()
    metrics = service.get_model_performance()
    return metrics
