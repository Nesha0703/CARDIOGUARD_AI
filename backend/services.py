"""
Service Layer
Business logic between API routes and ML engine.
"""

import os
import sys
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from ml.predict import CVDPredictor
from ml.risk_stratification import stratify_patient
from ml.treatment_recommender import recommend_treatments
from ml.alert_engine import generate_alerts, get_alert_statistics


class PatientService:
    """Singleton service managing patient data and ML operations."""

    _instance = None

    def __init__(self):
        self.patients = {}
        self.predictions = {}
        self.all_alerts = []
        self.predictor = CVDPredictor()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def initialize(self):
        """Initialize service: load patients and ML model."""
        self._load_patients()
        self._load_model()
        self._generate_initial_predictions()

    def _load_patients(self):
        """Load patient data from JSON."""
        patients_path = os.path.join(BASE_DIR, "data", "patients.json")

        if not os.path.exists(patients_path):
            # Generate patients if not exists
            from data.synthetic_patients import generate_all_patients
            patients_list = generate_all_patients(50)
            os.makedirs(os.path.dirname(patients_path), exist_ok=True)
            with open(patients_path, "w") as f:
                json.dump(patients_list, f, indent=2)
        else:
            with open(patients_path, "r") as f:
                patients_list = json.load(f)

        self.patients = {p["id"]: p for p in patients_list}

    def _load_model(self):
        """Load the trained ML model."""
        try:
            self.predictor.load_model()
        except FileNotFoundError:
            print("WARNING: ML model not found. Run 'python ml/train_model.py' first.")
            print("Predictions will not be available until model is trained.")

    def _generate_initial_predictions(self):
        """Generate predictions for all patients at startup."""
        if not self.predictor.model_loaded:
            return

        self.all_alerts = []

        for patient_id, patient in self.patients.items():
            try:
                prediction = self.predictor.predict(patient)
                stratification = stratify_patient(
                    prediction["risk_probability"],
                    prediction["risk_category"],
                    patient,
                )
                treatment = recommend_treatments(patient, prediction)
                alerts = generate_alerts(patient, prediction)

                self.predictions[patient_id] = {
                    "prediction": prediction,
                    "stratification": stratification,
                    "treatment": treatment,
                    "alerts": alerts,
                }

                self.all_alerts.extend(alerts)
            except Exception as e:
                print(f"Error processing patient {patient_id}: {e}")

    def get_all_patients(self) -> list:
        """Get all patients with summary prediction data."""
        result = []
        for pid, patient in self.patients.items():
            summary = {
                "id": patient["id"],
                "first_name": patient["first_name"],
                "last_name": patient["last_name"],
                "age": patient["age"],
                "sex": patient["sex"],
                "blood_type": patient.get("blood_type", "Unknown"),
                "conditions": patient.get("conditions", []),
                "medications_count": len(patient.get("medications", [])),
                "registered_date": patient.get("registered_date", ""),
            }

            # Add prediction summary if available
            pred_data = self.predictions.get(pid, {})
            if pred_data:
                pred = pred_data["prediction"]
                summary["risk_probability"] = pred["risk_probability"]
                summary["risk_category"] = pred["risk_category"]
                summary["risk_level"] = pred["risk_level"]
                summary["alerts_count"] = len(pred_data.get("alerts", []))
            else:
                summary["risk_probability"] = None
                summary["risk_category"] = "Unknown"
                summary["risk_level"] = 0
                summary["alerts_count"] = 0

            result.append(summary)
        return result

    def get_patient(self, patient_id: str) -> dict:
        """Get a single patient with full details."""
        return self.patients.get(patient_id)

    def get_patient_history(self, patient_id: str) -> list:
        """Get patient visit history."""
        patient = self.patients.get(patient_id)
        if patient:
            return patient.get("visit_history", [])
        return []

    def predict_patient(self, patient_id: str) -> dict:
        """Get or run prediction for a patient."""
        if patient_id in self.predictions:
            return self.predictions[patient_id]["prediction"]
        return None

    def predict_custom(self, patient_data: dict) -> dict:
        """Run prediction with custom patient data."""
        if not self.predictor.model_loaded:
            return {"error": "Model not loaded"}
        return self.predictor.predict(patient_data)

    def get_stratification(self, patient_id: str) -> dict:
        """Get risk stratification for a patient."""
        if patient_id in self.predictions:
            return self.predictions[patient_id]["stratification"]
        return None

    def get_treatment(self, patient_id: str) -> dict:
        """Get treatment recommendations for a patient."""
        if patient_id in self.predictions:
            return self.predictions[patient_id]["treatment"]
        return None

    def get_alerts(self, patient_id: str = None) -> list:
        """Get alerts, optionally filtered by patient."""
        if patient_id:
            return [a for a in self.all_alerts if a.get("patient_id") == patient_id]
        return self.all_alerts

    def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert by ID."""
        for alert in self.all_alerts:
            if alert.get("id") == alert_id:
                alert["acknowledged"] = True
                return True
        return False

    def get_dashboard_stats(self) -> dict:
        """Get aggregate dashboard statistics."""
        total_patients = len(self.patients)
        predictions = self.predictions

        risk_distribution = {"Low": 0, "Moderate": 0, "High": 0, "Critical": 0, "Unknown": 0}
        total_risk_prob = 0
        predicted_count = 0

        for pid, pred_data in predictions.items():
            pred = pred_data["prediction"]
            cat = pred["risk_category"]
            risk_distribution[cat] = risk_distribution.get(cat, 0) + 1
            total_risk_prob += pred["risk_probability"]
            predicted_count += 1

        alert_stats = get_alert_statistics(self.all_alerts)

        # Model metrics
        model_metrics = {}
        metrics_path = os.path.join(BASE_DIR, "models", "model_metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path, "r") as f:
                model_metrics = json.load(f)

        return {
            "total_patients": total_patients,
            "predicted_patients": predicted_count,
            "average_risk": round(total_risk_prob / max(predicted_count, 1), 1),
            "high_risk_count": risk_distribution.get("High", 0) + risk_distribution.get("Critical", 0),
            "risk_distribution": risk_distribution,
            "alert_statistics": alert_stats,
            "model_metrics": model_metrics,
        }

    def get_model_performance(self) -> dict:
        """Get model performance metrics."""
        metrics_path = os.path.join(BASE_DIR, "models", "model_metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path, "r") as f:
                return json.load(f)
        return {"error": "Model metrics not available. Train the model first."}
