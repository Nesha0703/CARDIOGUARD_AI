"""
Risk Stratification & Preventive Care Module
Stratifies patients into risk tiers and recommends preventive interventions.
"""


# Risk tier definitions with preventive care guidelines
RISK_TIERS = {
    "Low": {
        "level": 1,
        "color": "#10b981",
        "description": "Low risk of cardiovascular events in the next 10 years",
        "monitoring_interval": "Annual checkup",
        "preventive_measures": [
            "Maintain healthy diet (Mediterranean or DASH diet)",
            "Regular exercise (150 min moderate-intensity/week)",
            "Avoid smoking and limit alcohol consumption",
            "Annual lipid panel and blood pressure screening",
            "Maintain BMI between 18.5-24.9",
        ],
        "lifestyle_changes": [
            {"category": "Diet", "recommendation": "Increase fruits, vegetables, whole grains; limit saturated fats"},
            {"category": "Exercise", "recommendation": "30 minutes of moderate activity, 5 days/week"},
            {"category": "Stress", "recommendation": "Practice stress management techniques (meditation, yoga)"},
            {"category": "Sleep", "recommendation": "Maintain 7-9 hours of quality sleep per night"},
        ],
    },
    "Moderate": {
        "level": 2,
        "color": "#f59e0b",
        "description": "Moderate risk; lifestyle modifications strongly recommended",
        "monitoring_interval": "Every 6 months",
        "preventive_measures": [
            "Aggressive lifestyle modification program",
            "Consider statin therapy if LDL > 130 mg/dL",
            "Blood pressure monitoring at home (twice weekly)",
            "HbA1c screening every 6 months",
            "Cardiac stress test recommended",
            "Dietary counseling with registered dietitian",
        ],
        "lifestyle_changes": [
            {"category": "Diet", "recommendation": "Strict DASH diet; sodium intake < 2300mg/day"},
            {"category": "Exercise", "recommendation": "40 minutes of moderate-to-vigorous activity, 3-4 days/week"},
            {"category": "Weight", "recommendation": "Achieve 5-10% weight loss if overweight"},
            {"category": "Monitoring", "recommendation": "Home blood pressure monitoring; maintain log"},
        ],
    },
    "High": {
        "level": 3,
        "color": "#ef4444",
        "description": "High risk; immediate medical intervention recommended",
        "monitoring_interval": "Every 3 months",
        "preventive_measures": [
            "Initiate or intensify statin therapy",
            "Blood pressure medication if systolic > 130 mmHg",
            "Aspirin therapy (discuss with physician)",
            "Echocardiogram and cardiac CT recommended",
            "Quarterly lipid panel and metabolic panel",
            "Smoking cessation program (if applicable)",
            "Referral to cardiologist",
        ],
        "lifestyle_changes": [
            {"category": "Diet", "recommendation": "Medically supervised diet plan; limit sodium < 1500mg/day"},
            {"category": "Exercise", "recommendation": "Cardiac rehabilitation exercise program"},
            {"category": "Medication", "recommendation": "Strict medication adherence; use pill organizer"},
            {"category": "Monitoring", "recommendation": "Daily blood pressure and weight monitoring"},
        ],
    },
    "Critical": {
        "level": 4,
        "color": "#dc2626",
        "description": "Critical risk; urgent clinical assessment required",
        "monitoring_interval": "Monthly or as directed by cardiologist",
        "preventive_measures": [
            "Immediate cardiologist referral",
            "Comprehensive cardiac workup (angiography consideration)",
            "Aggressive pharmacotherapy (high-intensity statins, dual antiplatelet)",
            "Continuous blood pressure management",
            "Glycemic control optimization (HbA1c target < 7%)",
            "Consider cardiac rehabilitation program",
            "Mental health support referral",
            "Emergency action plan education",
        ],
        "lifestyle_changes": [
            {"category": "Medical", "recommendation": "Weekly check-ins with healthcare team"},
            {"category": "Diet", "recommendation": "Registered dietitian-supervised cardiac diet"},
            {"category": "Activity", "recommendation": "Supervised cardiac rehabilitation only"},
            {"category": "Emergency", "recommendation": "Learn CPR; keep emergency contacts accessible"},
        ],
    },
}


def stratify_patient(risk_probability: float, risk_category: str, patient_data: dict) -> dict:
    """
    Stratify a patient into a risk tier with preventive care recommendations.

    Args:
        risk_probability: CVD risk probability (0-100)
        risk_category: Risk category string (Low/Moderate/High/Critical)
        patient_data: Patient demographic and clinical data

    Returns:
        Complete risk stratification with preventive care plan
    """
    tier = RISK_TIERS.get(risk_category, RISK_TIERS["Low"])

    # Calculate composite risk score (0-100)
    composite_score = _calculate_composite_score(risk_probability, patient_data)

    # Generate personalized recommendations
    personalized_recs = _personalize_recommendations(tier, patient_data)

    # Risk trend analysis (simulated)
    risk_trend = _analyze_risk_trend(patient_data)

    return {
        "risk_tier": risk_category,
        "tier_level": tier["level"],
        "tier_color": tier["color"],
        "tier_description": tier["description"],
        "composite_risk_score": composite_score,
        "monitoring_interval": tier["monitoring_interval"],
        "preventive_measures": tier["preventive_measures"],
        "lifestyle_changes": personalized_recs,
        "risk_trend": risk_trend,
        "next_steps": _get_next_steps(risk_category, patient_data),
    }


def _calculate_composite_score(risk_probability: float, patient_data: dict) -> int:
    """Calculate a composite risk score considering multiple factors."""
    score = risk_probability * 0.5  # ML prediction contributes 50%

    # Age factor (up to 15 points)
    age = patient_data.get("age", 50)
    if age > 65:
        score += 15
    elif age > 55:
        score += 10
    elif age > 45:
        score += 5

    # Blood pressure factor (up to 15 points)
    bp = patient_data.get("trestbps", 120)
    if bp > 160:
        score += 15
    elif bp > 140:
        score += 10
    elif bp > 130:
        score += 5

    # Cholesterol factor (up to 10 points)
    chol = patient_data.get("chol", 200)
    if chol > 280:
        score += 10
    elif chol > 240:
        score += 7
    elif chol > 200:
        score += 3

    # Diabetes factor (up to 10 points)
    if patient_data.get("fbs", 0) == 1:
        score += 10

    return min(100, int(round(score)))


def _personalize_recommendations(tier: dict, patient_data: dict) -> list:
    """Personalize lifestyle recommendations based on patient data."""
    recs = list(tier["lifestyle_changes"])  # Copy base recommendations

    # Add smoking-specific recommendation
    smoking = patient_data.get("smoking_status", "Never")
    if smoking == "Current":
        recs.append({
            "category": "Smoking",
            "recommendation": "URGENT: Enroll in smoking cessation program. Consider nicotine replacement therapy.",
        })
    elif smoking == "Former":
        recs.append({
            "category": "Smoking",
            "recommendation": "Maintain smoke-free status. Avoid secondhand smoke exposure.",
        })

    # BMI-specific recommendation
    bmi = patient_data.get("bmi", 25.0)
    if bmi > 30:
        recs.append({
            "category": "Weight",
            "recommendation": f"BMI is {bmi} (obese range). Target 5-10% weight reduction over 6 months.",
        })
    elif bmi > 25:
        recs.append({
            "category": "Weight",
            "recommendation": f"BMI is {bmi} (overweight). Aim for gradual weight loss through diet and exercise.",
        })

    # Family history
    if patient_data.get("family_history_cvd", False):
        recs.append({
            "category": "Genetics",
            "recommendation": "Family history of CVD detected. Earlier and more frequent screening recommended.",
        })

    return recs


def _analyze_risk_trend(patient_data: dict) -> dict:
    """Analyze risk trend from visit history."""
    visits = patient_data.get("visit_history", [])

    if len(visits) < 2:
        return {"direction": "stable", "data_points": [], "summary": "Insufficient data for trend analysis"}

    # Extract BP trend
    bp_values = [v.get("systolic_bp", 120) for v in visits]
    chol_values = [v.get("cholesterol", 200) for v in visits]
    dates = [v.get("date", "") for v in visits]

    # Determine trend direction
    if len(bp_values) >= 3:
        recent_avg = sum(bp_values[-3:]) / 3
        older_avg = sum(bp_values[:3]) / 3
        if recent_avg > older_avg + 5:
            direction = "worsening"
        elif recent_avg < older_avg - 5:
            direction = "improving"
        else:
            direction = "stable"
    else:
        direction = "stable"

    return {
        "direction": direction,
        "data_points": [
            {"date": d, "systolic_bp": bp, "cholesterol": ch}
            for d, bp, ch in zip(dates, bp_values, chol_values)
        ],
        "summary": {
            "worsening": "Risk indicators are trending upward. Intervention recommended.",
            "improving": "Risk indicators are improving. Continue current management.",
            "stable": "Risk indicators are stable. Maintain current plan.",
        }.get(direction, "Stable"),
    }


def _get_next_steps(risk_category: str, patient_data: dict) -> list:
    """Generate actionable next steps for the physician."""
    steps = []

    if risk_category in ("High", "Critical"):
        steps.append("Schedule cardiologist consultation within 1 week")
        steps.append("Order comprehensive cardiac panel (BNP, Troponin, CRP)")
        steps.append("Review and optimize current medication regimen")

    if risk_category == "Critical":
        steps.append("Consider cardiac catheterization evaluation")
        steps.append("Arrange cardiac rehabilitation assessment")

    if patient_data.get("fbs", 0) == 1:
        steps.append("Refer to endocrinologist for diabetes management")

    if patient_data.get("trestbps", 120) > 140:
        steps.append("Initiate or adjust antihypertensive therapy")

    if patient_data.get("chol", 200) > 240:
        steps.append("Initiate or intensify statin therapy")

    if patient_data.get("smoking_status") == "Current":
        steps.append("Discuss smoking cessation options with patient")

    if not steps:
        steps.append("Continue routine monitoring per schedule")
        steps.append("Reinforce healthy lifestyle habits")

    return steps
