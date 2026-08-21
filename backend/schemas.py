"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional


class PatientPredictionRequest(BaseModel):
    """Request schema for CVD prediction."""
    age: int = Field(..., ge=0, le=120, description="Patient age in years")
    sex: int = Field(..., ge=0, le=1, description="Sex (0=female, 1=male)")
    cp: int = Field(..., ge=0, le=3, description="Chest pain type (0-3)")
    trestbps: int = Field(..., ge=60, le=250, description="Resting blood pressure (mmHg)")
    chol: int = Field(..., ge=100, le=600, description="Serum cholesterol (mg/dL)")
    fbs: int = Field(..., ge=0, le=1, description="Fasting blood sugar > 120 (0/1)")
    restecg: int = Field(..., ge=0, le=2, description="Resting ECG results (0-2)")
    thalach: int = Field(..., ge=40, le=220, description="Max heart rate achieved")
    exang: int = Field(..., ge=0, le=1, description="Exercise-induced angina (0/1)")
    oldpeak: float = Field(..., ge=0.0, le=10.0, description="ST depression")
    slope: int = Field(..., ge=0, le=2, description="Peak exercise ST slope (0-2)")
    ca: int = Field(..., ge=0, le=4, description="Number of major vessels (0-4)")
    thal: int = Field(..., ge=0, le=3, description="Thalassemia type (0-3)")

    class Config:
        json_schema_extra = {
            "example": {
                "age": 55,
                "sex": 1,
                "cp": 0,
                "trestbps": 140,
                "chol": 250,
                "fbs": 1,
                "restecg": 1,
                "thalach": 145,
                "exang": 1,
                "oldpeak": 2.3,
                "slope": 0,
                "ca": 1,
                "thal": 3,
            }
        }


class AlertAcknowledgeRequest(BaseModel):
    """Request schema for acknowledging an alert."""
    acknowledged_by: Optional[str] = Field(None, description="Name of the physician")
    notes: Optional[str] = Field(None, description="Additional notes")
