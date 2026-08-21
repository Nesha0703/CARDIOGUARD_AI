"""
CVD Prediction Module
Loads the trained model and provides prediction functions.
"""

import os
import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Feature definitions
NUMERIC_FEATURES = ["age", "trestbps", "chol", "thalach", "oldpeak"]
CATEGORICAL_FEATURES = ["sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal"]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Risk factor labels for human-readable output
FEATURE_LABELS = {
    "age": "Age",
    "sex": "Sex",
    "cp": "Chest Pain Type",
    "trestbps": "Resting Blood Pressure",
    "chol": "Serum Cholesterol",
    "fbs": "Fasting Blood Sugar > 120 mg/dl",
    "restecg": "Resting ECG Results",
    "thalach": "Max Heart Rate Achieved",
    "exang": "Exercise-Induced Angina",
    "oldpeak": "ST Depression (Exercise vs Rest)",
    "slope": "Peak Exercise ST Segment Slope",
    "ca": "Major Vessels (Fluoroscopy)",
    "thal": "Thalassemia",
}

# Clinical reference ranges for risk explanation
RISK_THRESHOLDS = {
    "trestbps": {"normal": (90, 120), "elevated": (121, 139), "high": (140, 200)},
    "chol": {"desirable": (0, 200), "borderline": (201, 239), "high": (240, 500)},
    "thalach": {"low": (60, 100), "normal": (100, 170), "high": (171, 220)},
    "fbs": {"normal": 0, "elevated": 1},
    "oldpeak": {"normal": (0, 1.0), "moderate": (1.1, 2.5), "severe": (2.6, 10)},
}


class CVDPredictor:
    """Cardiovascular Disease Risk Prediction Engine."""

    def __init__(self):
        self.model = None
        self.individual_model = None
        self.model_loaded = False

    def load_model(self):
        """Load the trained model from disk."""
        model_path = os.path.join(MODELS_DIR, "cvd_model.pkl")
        individual_path = os.path.join(MODELS_DIR, "cvd_model_individual.pkl")

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model not found at {model_path}. Run train_model.py first."
            )

        self.model = joblib.load(model_path)

        if os.path.exists(individual_path):
            self.individual_model = joblib.load(individual_path)

        self.model_loaded = True
        print("CVD Prediction model loaded successfully.")

    def predict(self, patient_data: dict) -> dict:
        """
        Predict cardiovascular disease risk for a patient.

        Args:
            patient_data: Dict with keys matching ALL_FEATURES

        Returns:
            Dict with risk_probability, risk_category, risk_factors, etc.
        """
        if not self.model_loaded:
            self.load_model()

        # Build feature dataframe
        features = {f: [patient_data.get(f, 0)] for f in ALL_FEATURES}
        X = pd.DataFrame(features)

        # Get prediction probability
        prob = self.model.predict_proba(X)[0]
        risk_prob = float(prob[1]) * 100  # Probability of heart disease (class 1)

        # Determine risk category
        risk_category = self._categorize_risk(risk_prob)

        # Get contributing risk factors
        risk_factors = self._analyze_risk_factors(patient_data, risk_prob)

        # Get feature importance from individual model
        feature_importance = self._get_patient_feature_importance(X)

        return {
            "risk_probability": round(risk_prob, 1),
            "risk_category": risk_category,
            "risk_level": self._risk_level_number(risk_category),
            "risk_factors": risk_factors,
            "feature_importance": feature_importance,
            "recommendation_urgency": self._get_urgency(risk_category),
            "confidence": float(round(max(prob) * 100, 1)),
        }

    def _categorize_risk(self, probability: float) -> str:
        """Categorize risk based on prediction probability."""
        if probability < 25:
            return "Low"
        elif probability < 50:
            return "Moderate"
        elif probability < 75:
            return "High"
        else:
            return "Critical"

    def _risk_level_number(self, category: str) -> int:
        """Convert risk category to a numerical level."""
        return {"Low": 1, "Moderate": 2, "High": 3, "Critical": 4}.get(category, 0)

    def _get_urgency(self, category: str) -> str:
        """Get recommendation urgency based on risk category."""
        return {
            "Low": "Routine follow-up",
            "Moderate": "Schedule follow-up within 2 weeks",
            "High": "Urgent evaluation recommended",
            "Critical": "Immediate clinical intervention required",
        }.get(category, "Unknown")

    def _analyze_risk_factors(self, patient_data: dict, risk_prob: float) -> list:
        """Analyze individual risk factors and their clinical significance."""
        factors = []

        # Blood pressure assessment
        bp = patient_data.get("trestbps", 120)
        if bp >= 140:
            factors.append({
                "factor": "Resting Blood Pressure",
                "value": f"{bp} mmHg",
                "status": "High",
                "severity": "high",
                "detail": "Hypertension Stage 1+" if bp < 160 else "Hypertension Stage 2+",
            })
        elif bp >= 121:
            factors.append({
                "factor": "Resting Blood Pressure",
                "value": f"{bp} mmHg",
                "status": "Elevated",
                "severity": "moderate",
                "detail": "Elevated blood pressure; monitor closely",
            })

        # Cholesterol assessment
        chol = patient_data.get("chol", 200)
        if chol >= 240:
            factors.append({
                "factor": "Serum Cholesterol",
                "value": f"{chol} mg/dL",
                "status": "High",
                "severity": "high",
                "detail": "High cholesterol increases plaque buildup risk",
            })
        elif chol >= 200:
            factors.append({
                "factor": "Serum Cholesterol",
                "value": f"{chol} mg/dL",
                "status": "Borderline High",
                "severity": "moderate",
                "detail": "Borderline high; lifestyle modifications recommended",
            })

        # Heart rate assessment
        thalach = patient_data.get("thalach", 150)
        if thalach < 120:
            factors.append({
                "factor": "Max Heart Rate",
                "value": f"{thalach} bpm",
                "status": "Below Expected",
                "severity": "moderate",
                "detail": "Lower-than-expected max HR may indicate cardiac limitation",
            })

        # Fasting blood sugar
        if patient_data.get("fbs", 0) == 1:
            factors.append({
                "factor": "Fasting Blood Sugar",
                "value": "> 120 mg/dL",
                "status": "Elevated",
                "severity": "moderate",
                "detail": "Elevated fasting glucose may indicate diabetes risk",
            })

        # Exercise-induced angina
        if patient_data.get("exang", 0) == 1:
            factors.append({
                "factor": "Exercise-Induced Angina",
                "value": "Present",
                "status": "Abnormal",
                "severity": "high",
                "detail": "Chest pain during exercise suggests coronary insufficiency",
            })

        # ST depression
        oldpeak = patient_data.get("oldpeak", 0)
        if oldpeak > 2.0:
            factors.append({
                "factor": "ST Depression",
                "value": f"{oldpeak}",
                "status": "Significant",
                "severity": "high",
                "detail": "Significant ST depression during exercise indicates ischemia",
            })
        elif oldpeak > 1.0:
            factors.append({
                "factor": "ST Depression",
                "value": f"{oldpeak}",
                "status": "Moderate",
                "severity": "moderate",
                "detail": "Moderate ST changes warrant further evaluation",
            })

        # Number of vessels colored by fluoroscopy
        ca = patient_data.get("ca", 0)
        if ca >= 2:
            factors.append({
                "factor": "Major Vessels (Fluoroscopy)",
                "value": str(ca),
                "status": "Multiple Vessel Disease",
                "severity": "high",
                "detail": f"{ca} major vessels affected; indicates significant CAD",
            })

        # Age risk
        age = patient_data.get("age", 50)
        sex = patient_data.get("sex", 1)
        if (sex == 1 and age >= 45) or (sex == 0 and age >= 55):
            factors.append({
                "factor": "Age",
                "value": str(age),
                "status": "Risk Factor",
                "severity": "low",
                "detail": "Age is a non-modifiable risk factor for CVD",
            })

        # Thalassemia
        thal = patient_data.get("thal", 2)
        if thal == 3:
            factors.append({
                "factor": "Thalassemia",
                "value": "Reversible Defect",
                "status": "Abnormal",
                "severity": "high",
                "detail": "Reversible thalassemia defect indicates ischemia",
            })

        return factors

    def _get_patient_feature_importance(self, X: pd.DataFrame) -> dict:
        """Get feature importance for this specific prediction."""
        try:
            model = self.individual_model or self.model
            if hasattr(model, "named_steps"):
                classifier = model.named_steps.get("classifier")
                if hasattr(classifier, "feature_importances_"):
                    preprocessor = model.named_steps["preprocessor"]
                    feature_names = preprocessor.get_feature_names_out()
                    importances = classifier.feature_importances_

                    # Aggregate back to original features
                    original_importance = {}
                    for name, imp in zip(feature_names, importances):
                        clean = name.replace("num__", "").replace("cat__", "")
                        # Get base feature name (before any encoding suffix)
                        base_feature = clean.split("_")[0]
                        if base_feature in FEATURE_LABELS:
                            label = FEATURE_LABELS[base_feature]
                            original_importance[label] = original_importance.get(label, 0) + round(float(imp), 4)

                    # Sort and return top features
                    sorted_importance = dict(
                        sorted(original_importance.items(), key=lambda x: x[1], reverse=True)
                    )
                    return sorted_importance
        except Exception:
            pass

        return {}


# Singleton predictor instance
predictor = CVDPredictor()
