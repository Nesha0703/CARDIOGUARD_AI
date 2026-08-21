"""
Treatment Recommendation Engine
Maps predicted conditions to evidence-based treatment paths.
"""


# Evidence-based treatment database
TREATMENT_DATABASE = {
    "hypertension": {
        "condition": "Hypertension",
        "treatments": [
            {
                "name": "ACE Inhibitors (e.g., Lisinopril, Ramipril)",
                "type": "Pharmacological",
                "efficacy": 0.85,
                "description": "First-line treatment for hypertension; also provides cardiovascular and renal protection.",
                "contraindications": ["Pregnancy", "History of angioedema", "Bilateral renal artery stenosis"],
                "side_effects": ["Dry cough", "Hyperkalemia", "Dizziness"],
                "monitoring": "Check serum creatinine and potassium within 1-2 weeks of initiation",
            },
            {
                "name": "ARBs (e.g., Losartan, Valsartan)",
                "type": "Pharmacological",
                "efficacy": 0.83,
                "description": "Alternative to ACE inhibitors; preferred when ACE inhibitor cough occurs.",
                "contraindications": ["Pregnancy", "Severe hepatic impairment"],
                "side_effects": ["Dizziness", "Hyperkalemia", "Fatigue"],
                "monitoring": "Renal function and potassium at baseline and 2-4 weeks",
            },
            {
                "name": "Calcium Channel Blockers (e.g., Amlodipine)",
                "type": "Pharmacological",
                "efficacy": 0.80,
                "description": "Effective for isolated systolic hypertension; well-tolerated in elderly.",
                "contraindications": ["Severe aortic stenosis", "Heart failure (non-dihydropyridine)"],
                "side_effects": ["Peripheral edema", "Headache", "Flushing"],
                "monitoring": "Blood pressure at 2-4 week intervals until stable",
            },
            {
                "name": "DASH Diet + Sodium Restriction",
                "type": "Lifestyle",
                "efficacy": 0.65,
                "description": "Dietary approach to reduce BP by 8-14 mmHg; sodium <2300mg/day.",
                "contraindications": [],
                "side_effects": [],
                "monitoring": "Home blood pressure monitoring; dietary log review monthly",
            },
        ],
    },
    "hyperlipidemia": {
        "condition": "Hyperlipidemia",
        "treatments": [
            {
                "name": "High-Intensity Statins (e.g., Atorvastatin 40-80mg)",
                "type": "Pharmacological",
                "efficacy": 0.90,
                "description": "First-line therapy; reduces LDL by ≥50%. Proven mortality benefit.",
                "contraindications": ["Active liver disease", "Pregnancy", "Unexplained persistent CK elevation"],
                "side_effects": ["Myalgia", "Hepatotoxicity (rare)", "New-onset diabetes (rare)"],
                "monitoring": "Lipid panel at 4-12 weeks; liver enzymes at baseline",
            },
            {
                "name": "Ezetimibe (Zetia)",
                "type": "Pharmacological",
                "efficacy": 0.72,
                "description": "Add-on to statins for additional 15-20% LDL reduction.",
                "contraindications": ["Severe hepatic impairment"],
                "side_effects": ["Diarrhea", "Fatigue", "Myalgia (with statin)"],
                "monitoring": "Lipid panel at 6-8 weeks after initiation",
            },
            {
                "name": "PCSK9 Inhibitors (e.g., Evolocumab)",
                "type": "Pharmacological",
                "efficacy": 0.93,
                "description": "For familial hypercholesterolemia or statin-intolerant patients; LDL reduction 50-60%.",
                "contraindications": ["Hypersensitivity to drug"],
                "side_effects": ["Injection site reactions", "Nasopharyngitis", "Back pain"],
                "monitoring": "Lipid panel at 4-8 weeks; assess injection technique",
            },
        ],
    },
    "coronary_artery_disease": {
        "condition": "Coronary Artery Disease",
        "treatments": [
            {
                "name": "Dual Antiplatelet Therapy (Aspirin + Clopidogrel)",
                "type": "Pharmacological",
                "efficacy": 0.82,
                "description": "Standard of care post-ACS or PCI; reduces thrombotic events.",
                "contraindications": ["Active bleeding", "Severe hepatic impairment", "History of ICH"],
                "side_effects": ["Bleeding risk", "GI upset", "Rash"],
                "monitoring": "CBC at baseline; bleeding assessment at each visit",
            },
            {
                "name": "Beta-Blockers (e.g., Metoprolol, Carvedilol)",
                "type": "Pharmacological",
                "efficacy": 0.78,
                "description": "Reduces heart rate and myocardial oxygen demand; post-MI mortality benefit.",
                "contraindications": ["Severe bradycardia", "Decompensated heart failure", "Severe asthma"],
                "side_effects": ["Fatigue", "Bradycardia", "Cold extremities", "Depression"],
                "monitoring": "Heart rate and blood pressure at each visit; ECG annually",
            },
            {
                "name": "Coronary Revascularization (PCI/CABG)",
                "type": "Procedural",
                "efficacy": 0.88,
                "description": "For significant stenosis with symptoms/ischemia; PCI for 1-2 vessel, CABG for multivessel.",
                "contraindications": ["High surgical risk", "Diffuse disease not amenable to revascularization"],
                "side_effects": ["Procedural complications", "Restenosis", "Infection"],
                "monitoring": "Cardiac rehabilitation; stress testing at 3-6 months post-procedure",
            },
            {
                "name": "Cardiac Rehabilitation Program",
                "type": "Lifestyle",
                "efficacy": 0.75,
                "description": "Structured exercise, education, and counseling; reduces mortality by 20-25%.",
                "contraindications": ["Unstable angina", "Uncontrolled arrhythmias"],
                "side_effects": [],
                "monitoring": "Exercise tolerance testing; 12-week supervised program",
            },
        ],
    },
    "diabetes_management": {
        "condition": "Diabetes Management (CVD Risk Reduction)",
        "treatments": [
            {
                "name": "Metformin",
                "type": "Pharmacological",
                "efficacy": 0.80,
                "description": "First-line for T2DM; cardiovascular mortality benefit; HbA1c reduction 1-1.5%.",
                "contraindications": ["eGFR <30", "Acute/chronic metabolic acidosis"],
                "side_effects": ["GI upset", "Lactic acidosis (rare)", "B12 deficiency"],
                "monitoring": "HbA1c every 3 months; renal function annually",
            },
            {
                "name": "SGLT2 Inhibitors (e.g., Empagliflozin, Dapagliflozin)",
                "type": "Pharmacological",
                "efficacy": 0.85,
                "description": "Proven cardiovascular and renal benefit independent of glycemic control.",
                "contraindications": ["Type 1 diabetes", "Severe renal impairment", "Recurrent UTIs"],
                "side_effects": ["Genital mycotic infections", "Urinary tract infections", "Diabetic ketoacidosis (rare)"],
                "monitoring": "Renal function, volume status; HbA1c every 3 months",
            },
            {
                "name": "GLP-1 Receptor Agonists (e.g., Liraglutide, Semaglutide)",
                "type": "Pharmacological",
                "efficacy": 0.87,
                "description": "Cardiovascular mortality benefit; promotes weight loss; HbA1c reduction 1-1.8%.",
                "contraindications": ["Personal/family history of medullary thyroid carcinoma", "MEN2 syndrome"],
                "side_effects": ["Nausea", "Vomiting", "Pancreatitis (rare)"],
                "monitoring": "HbA1c every 3 months; weight; GI tolerance",
            },
        ],
    },
    "heart_failure": {
        "condition": "Heart Failure Prevention",
        "treatments": [
            {
                "name": "ACE Inhibitors / ARBs + Beta-Blockers",
                "type": "Pharmacological",
                "efficacy": 0.82,
                "description": "Cornerstone of HFrEF therapy; mortality and hospitalization reduction.",
                "contraindications": ["Cardiogenic shock", "Severe hypotension"],
                "side_effects": ["Hypotension", "Renal impairment", "Hyperkalemia"],
                "monitoring": "Renal function, potassium, BP at 1-2 weeks then quarterly",
            },
            {
                "name": "ARNI (Sacubitril/Valsartan)",
                "type": "Pharmacological",
                "efficacy": 0.88,
                "description": "Superior to ACE inhibitors for HFrEF; significant mortality reduction.",
                "contraindications": ["History of angioedema", "Concomitant ACE inhibitor use", "Pregnancy"],
                "side_effects": ["Hypotension", "Hyperkalemia", "Renal impairment", "Angioedema (rare)"],
                "monitoring": "BP, renal function, potassium within 1-2 weeks; dose titration every 2-4 weeks",
            },
            {
                "name": "Mineralocorticoid Receptor Antagonists (e.g., Spironolactone)",
                "type": "Pharmacological",
                "efficacy": 0.76,
                "description": "Additional mortality benefit in HFrEF; potassium-sparing diuretic.",
                "contraindications": ["Severe renal impairment", "Hyperkalemia >5.0"],
                "side_effects": ["Hyperkalemia", "Gynecomastia", "Renal dysfunction"],
                "monitoring": "Potassium and creatinine at 3 days, 1 week, and monthly",
            },
        ],
    },
}


def recommend_treatments(patient_data: dict, prediction_result: dict) -> dict:
    """
    Generate treatment recommendations based on patient data and prediction.

    Args:
        patient_data: Complete patient record
        prediction_result: Output from CVDPredictor.predict()

    Returns:
        Treatment recommendations with confidence scores
    """
    recommendations = []
    risk_prob = prediction_result.get("risk_probability", 0)
    risk_category = prediction_result.get("risk_category", "Low")
    risk_factors = prediction_result.get("risk_factors", [])

    # Determine applicable conditions
    applicable_conditions = _identify_conditions(patient_data, risk_factors, risk_prob)

    for condition_key in applicable_conditions:
        if condition_key in TREATMENT_DATABASE:
            condition_data = TREATMENT_DATABASE[condition_key]
            treatments = _filter_treatments(
                condition_data["treatments"],
                patient_data,
            )

            # Calculate confidence scores based on risk and patient factors
            scored_treatments = []
            for treatment in treatments:
                confidence = _calculate_treatment_confidence(
                    treatment, patient_data, risk_prob, risk_category
                )
                scored_treatments.append({
                    **treatment,
                    "confidence_score": confidence,
                    "applicable_condition": condition_data["condition"],
                })

            # Sort by confidence score
            scored_treatments.sort(key=lambda x: x["confidence_score"], reverse=True)
            recommendations.extend(scored_treatments)

    # De-duplicate and sort overall recommendations
    seen_names = set()
    unique_recs = []
    for rec in sorted(recommendations, key=lambda x: x["confidence_score"], reverse=True):
        if rec["name"] not in seen_names:
            seen_names.add(rec["name"])
            unique_recs.append(rec)

    return {
        "patient_id": patient_data.get("id", ""),
        "risk_category": risk_category,
        "risk_probability": risk_prob,
        "applicable_conditions": list(set(
            r["applicable_condition"] for r in unique_recs
        )),
        "treatment_recommendations": unique_recs[:10],  # Top 10
        "general_guidelines": _get_general_guidelines(risk_category),
        "follow_up_schedule": _get_follow_up_schedule(risk_category),
    }


def _identify_conditions(patient_data: dict, risk_factors: list, risk_prob: float) -> list:
    """Identify applicable conditions based on patient data and risk factors."""
    conditions = []

    bp = patient_data.get("trestbps", 120)
    if bp >= 130:
        conditions.append("hypertension")

    chol = patient_data.get("chol", 200)
    if chol >= 200:
        conditions.append("hyperlipidemia")

    if patient_data.get("fbs", 0) == 1:
        conditions.append("diabetes_management")

    if risk_prob >= 50:
        conditions.append("coronary_artery_disease")

    if risk_prob >= 70:
        conditions.append("heart_failure")

    # Check existing conditions from patient record
    existing = patient_data.get("conditions", [])
    if "Coronary Artery Disease" in existing:
        if "coronary_artery_disease" not in conditions:
            conditions.append("coronary_artery_disease")
    if "Heart Failure" in existing:
        if "heart_failure" not in conditions:
            conditions.append("heart_failure")

    return conditions


def _filter_treatments(treatments: list, patient_data: dict) -> list:
    """Filter treatments based on patient's allergies and contraindications."""
    allergies = [a.lower() for a in patient_data.get("allergies", [])]
    filtered = []

    for treatment in treatments:
        # Check if patient has allergy to the treatment
        treatment_name_lower = treatment["name"].lower()
        has_allergy = any(allergy in treatment_name_lower for allergy in allergies)

        if not has_allergy:
            filtered.append(treatment)

    return filtered


def _calculate_treatment_confidence(treatment: dict, patient_data: dict, risk_prob: float, risk_category: str) -> float:
    """Calculate confidence score for a treatment recommendation."""
    base_confidence = treatment.get("efficacy", 0.5) * 100

    # Adjust based on risk level
    risk_multiplier = {
        "Low": 0.8,
        "Moderate": 0.9,
        "High": 1.0,
        "Critical": 1.1,
    }.get(risk_category, 1.0)

    # Lifestyle interventions get higher confidence for lower risk
    if treatment.get("type") == "Lifestyle":
        if risk_category in ("Low", "Moderate"):
            risk_multiplier *= 1.15
        else:
            risk_multiplier *= 0.9  # Still recommend but lower priority vs pharma

    # Procedural interventions only high confidence for high/critical
    if treatment.get("type") == "Procedural":
        if risk_category in ("Low", "Moderate"):
            risk_multiplier *= 0.5

    confidence = min(99, base_confidence * risk_multiplier)
    return round(confidence, 1)


def _get_general_guidelines(risk_category: str) -> list:
    """Get general treatment guidelines based on risk category."""
    guidelines = [
        "All treatment decisions should be made in consultation with the patient's healthcare team",
        "Consider patient preferences and quality of life in treatment selection",
        "Monitor for drug interactions with existing medications",
    ]

    if risk_category in ("High", "Critical"):
        guidelines.extend([
            "Prioritize evidence-based therapies with proven mortality benefit",
            "Consider multidisciplinary team approach (cardiology, endocrinology, nutrition)",
            "Ensure patient has emergency action plan",
        ])

    return guidelines


def _get_follow_up_schedule(risk_category: str) -> dict:
    """Get recommended follow-up schedule."""
    schedules = {
        "Low": {
            "next_visit": "12 months",
            "labs": "Annual lipid panel, fasting glucose",
            "imaging": "As clinically indicated",
        },
        "Moderate": {
            "next_visit": "6 months",
            "labs": "Lipid panel, HbA1c, metabolic panel every 6 months",
            "imaging": "Echocardiogram if not done in past 2 years",
        },
        "High": {
            "next_visit": "3 months",
            "labs": "Comprehensive metabolic panel, lipid panel, BNP every 3 months",
            "imaging": "Cardiac stress test; coronary CT angiography if indicated",
        },
        "Critical": {
            "next_visit": "1 month",
            "labs": "Monthly metabolic panel, troponin, BNP; weekly BP log review",
            "imaging": "Urgent cardiac catheterization evaluation; echocardiogram",
        },
    }
    return schedules.get(risk_category, schedules["Low"])
