"""
Decision Support Alert Engine
Generates clinical alerts for anomalies, urgent care needs, and alternative diagnoses.
"""

from datetime import datetime
import random

random.seed(42)

# Alert priority levels
PRIORITY_CRITICAL = "critical"
PRIORITY_WARNING = "warning"
PRIORITY_INFO = "info"

# Vital sign thresholds for anomaly detection
VITAL_THRESHOLDS = {
    "systolic_bp": {
        "critical_high": 180,
        "high": 160,
        "elevated": 140,
        "low": 90,
        "critical_low": 80,
    },
    "diastolic_bp": {
        "critical_high": 120,
        "high": 100,
        "elevated": 90,
        "low": 60,
        "critical_low": 50,
    },
    "heart_rate": {
        "critical_high": 150,
        "high": 120,
        "elevated": 100,
        "low": 50,
        "critical_low": 40,
    },
    "cholesterol": {
        "critical_high": 350,
        "high": 280,
        "elevated": 240,
    },
    "troponin": {
        "critical_high": 0.1,
        "high": 0.04,
        "elevated": 0.02,
    },
    "bnp": {
        "critical_high": 400,
        "high": 200,
        "elevated": 100,
    },
    "crp": {
        "critical_high": 10.0,
        "high": 5.0,
        "elevated": 3.0,
    },
    "hba1c": {
        "critical_high": 10.0,
        "high": 8.0,
        "elevated": 6.5,
    },
    "egfr": {
        "low": 60,
        "critical_low": 30,
    },
}

# Alternative diagnosis suggestions
ALTERNATIVE_DIAGNOSES = {
    "chest_pain_non_cardiac": {
        "condition": "Non-Cardiac Chest Pain",
        "triggers": ["cp_present", "low_troponin", "normal_ecg"],
        "description": "Consider musculoskeletal, GI (GERD), or anxiety-related causes",
        "recommended_tests": ["Upper GI endoscopy", "Chest X-ray", "Anxiety screening (GAD-7)"],
    },
    "pulmonary_embolism": {
        "condition": "Pulmonary Embolism",
        "triggers": ["tachycardia", "dyspnea", "chest_pain"],
        "description": "Elevated heart rate with chest pain may indicate PE",
        "recommended_tests": ["D-dimer", "CT Pulmonary Angiography", "Wells Score calculation"],
    },
    "thyroid_disorder": {
        "condition": "Thyroid Disorder",
        "triggers": ["tachycardia", "weight_change", "fatigue"],
        "description": "Hyperthyroidism can mimic cardiac symptoms",
        "recommended_tests": ["TSH", "Free T4", "Free T3"],
    },
    "anemia": {
        "condition": "Anemia",
        "triggers": ["tachycardia", "fatigue", "low_exercise_tolerance"],
        "description": "Anemia can cause tachycardia and mimic cardiac insufficiency",
        "recommended_tests": ["CBC with differential", "Iron studies", "Reticulocyte count"],
    },
    "metabolic_syndrome": {
        "condition": "Metabolic Syndrome",
        "triggers": ["obesity", "hypertension", "elevated_glucose", "dyslipidemia"],
        "description": "Cluster of conditions increasing CVD risk",
        "recommended_tests": ["Waist circumference", "Fasting lipid panel", "Fasting glucose", "BP measurement"],
    },
}


def generate_alerts(patient_data: dict, prediction_result: dict = None) -> list:
    """
    Generate clinical decision-support alerts for a patient.

    Args:
        patient_data: Complete patient record
        prediction_result: Optional prediction output from CVDPredictor

    Returns:
        List of prioritized alerts
    """
    alerts = []
    alert_id_counter = 1

    # 1. Vital sign anomaly alerts
    vital_alerts = _check_vitals(patient_data, alert_id_counter)
    alerts.extend(vital_alerts)
    alert_id_counter += len(vital_alerts)

    # 2. Lab result anomaly alerts
    lab_alerts = _check_lab_results(patient_data, alert_id_counter)
    alerts.extend(lab_alerts)
    alert_id_counter += len(lab_alerts)

    # 3. Prediction-based alerts
    if prediction_result:
        pred_alerts = _check_prediction(patient_data, prediction_result, alert_id_counter)
        alerts.extend(pred_alerts)
        alert_id_counter += len(pred_alerts)

    # 4. Medication interaction alerts
    med_alerts = _check_medications(patient_data, alert_id_counter)
    alerts.extend(med_alerts)
    alert_id_counter += len(med_alerts)

    # 5. Alternative diagnosis suggestions
    alt_alerts = _suggest_alternatives(patient_data, prediction_result, alert_id_counter)
    alerts.extend(alt_alerts)
    alert_id_counter += len(alt_alerts)

    # 6. Trend-based alerts
    trend_alerts = _check_trends(patient_data, alert_id_counter)
    alerts.extend(trend_alerts)
    alert_id_counter += len(trend_alerts)

    # Sort by priority (critical first, then warning, then info)
    priority_order = {PRIORITY_CRITICAL: 0, PRIORITY_WARNING: 1, PRIORITY_INFO: 2}
    alerts.sort(key=lambda x: priority_order.get(x["priority"], 3))

    # Add sequential IDs
    for i, alert in enumerate(alerts):
        alert["id"] = f"ALT-{patient_data.get('id', 'UNK')}-{i + 1:03d}"

    return alerts


def _check_vitals(patient_data: dict, id_start: int) -> list:
    """Check vital signs against clinical thresholds."""
    alerts = []
    now = datetime.now().isoformat()

    # Blood pressure
    bp = patient_data.get("trestbps", 120)
    if bp >= VITAL_THRESHOLDS["systolic_bp"]["critical_high"]:
        alerts.append({
            "type": "vital_anomaly",
            "priority": PRIORITY_CRITICAL,
            "title": "CRITICAL: Hypertensive Crisis",
            "message": f"Systolic BP is {bp} mmHg (≥180). Immediate intervention required.",
            "recommended_action": "Administer IV antihypertensive. Monitor BP every 5 minutes. Rule out end-organ damage.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "vitals",
        })
    elif bp >= VITAL_THRESHOLDS["systolic_bp"]["high"]:
        alerts.append({
            "type": "vital_anomaly",
            "priority": PRIORITY_WARNING,
            "title": "High Blood Pressure",
            "message": f"Systolic BP is {bp} mmHg (≥160). Stage 2 Hypertension.",
            "recommended_action": "Review current antihypertensive regimen. Consider medication adjustment. Recheck in 1 hour.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "vitals",
        })
    elif bp >= VITAL_THRESHOLDS["systolic_bp"]["elevated"]:
        alerts.append({
            "type": "vital_anomaly",
            "priority": PRIORITY_INFO,
            "title": "Elevated Blood Pressure",
            "message": f"Systolic BP is {bp} mmHg (≥140). Stage 1 Hypertension.",
            "recommended_action": "Confirm with repeated measurements. Lifestyle counseling. Consider pharmacotherapy.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "vitals",
        })

    # Heart rate
    thalach = patient_data.get("thalach", 150)
    if thalach <= VITAL_THRESHOLDS["heart_rate"]["critical_low"]:
        alerts.append({
            "type": "vital_anomaly",
            "priority": PRIORITY_CRITICAL,
            "title": "CRITICAL: Severe Bradycardia",
            "message": f"Heart rate is {thalach} bpm (≤40). Immediate evaluation required.",
            "recommended_action": "12-lead ECG immediately. Assess hemodynamic stability. Consider atropine or pacing.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "vitals",
        })

    return alerts


def _check_lab_results(patient_data: dict, id_start: int) -> list:
    """Check lab results for abnormalities."""
    alerts = []
    labs = patient_data.get("lab_results", {})
    now = datetime.now().isoformat()

    # Troponin
    troponin = labs.get("troponin", 0)
    if troponin >= VITAL_THRESHOLDS["troponin"]["critical_high"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_CRITICAL,
            "title": "CRITICAL: Elevated Troponin",
            "message": f"Troponin level is {troponin} ng/mL (≥0.1). Possible acute MI.",
            "recommended_action": "Repeat troponin in 3-6 hours. Obtain 12-lead ECG. Cardiology consultation STAT.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })
    elif troponin >= VITAL_THRESHOLDS["troponin"]["elevated"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_WARNING,
            "title": "Elevated Troponin",
            "message": f"Troponin level is {troponin} ng/mL (≥0.02). Monitor for acute coronary syndrome.",
            "recommended_action": "Serial troponin measurements every 6 hours. ECG monitoring. Consider cardiology consult.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })

    # BNP
    bnp = labs.get("bnp", 50)
    if bnp >= VITAL_THRESHOLDS["bnp"]["critical_high"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_CRITICAL,
            "title": "CRITICAL: Elevated BNP",
            "message": f"BNP level is {bnp} pg/mL (≥400). High suspicion for heart failure.",
            "recommended_action": "Echocardiogram urgently. Assess for volume overload. Cardiology consultation.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })
    elif bnp >= VITAL_THRESHOLDS["bnp"]["elevated"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_WARNING,
            "title": "Elevated BNP",
            "message": f"BNP level is {bnp} pg/mL (≥100). Evaluate for possible heart failure.",
            "recommended_action": "Echocardiogram if not done recently. Chest X-ray for pulmonary congestion.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })

    # CRP (inflammation marker)
    crp = labs.get("crp", 1.0)
    if crp >= VITAL_THRESHOLDS["crp"]["high"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_WARNING,
            "title": "Elevated CRP",
            "message": f"CRP level is {crp} mg/L (≥5.0). Significant systemic inflammation.",
            "recommended_action": "Investigate source of inflammation. Consider cardiovascular risk reassessment.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })

    # HbA1c
    hba1c = labs.get("hba1c", 5.5)
    if hba1c >= VITAL_THRESHOLDS["hba1c"]["high"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_WARNING,
            "title": "Poorly Controlled Diabetes",
            "message": f"HbA1c is {hba1c}% (≥8.0%). Suboptimal glycemic control increases CVD risk.",
            "recommended_action": "Review diabetes management plan. Consider medication intensification. Dietary counseling.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })

    # eGFR (kidney function)
    egfr = labs.get("egfr", 90)
    if egfr <= VITAL_THRESHOLDS["egfr"]["critical_low"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_CRITICAL,
            "title": "CRITICAL: Severe Renal Impairment",
            "message": f"eGFR is {egfr} mL/min (≤30). Stage 4+ CKD. Increases CVD risk significantly.",
            "recommended_action": "Nephrology referral. Review all medications for renal dosing. Avoid nephrotoxic agents.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })
    elif egfr <= VITAL_THRESHOLDS["egfr"]["low"]:
        alerts.append({
            "type": "lab_anomaly",
            "priority": PRIORITY_WARNING,
            "title": "Reduced Renal Function",
            "message": f"eGFR is {egfr} mL/min (≤60). Moderate CKD. Monitor closely.",
            "recommended_action": "Monitor renal function quarterly. Adjust renally cleared medications.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "labs",
        })

    return alerts


def _check_prediction(patient_data: dict, prediction_result: dict, id_start: int) -> list:
    """Generate alerts based on ML prediction results."""
    alerts = []
    now = datetime.now().isoformat()

    risk_prob = prediction_result.get("risk_probability", 0)
    risk_category = prediction_result.get("risk_category", "Low")
    confidence = prediction_result.get("confidence", 50)

    if risk_category == "Critical":
        alerts.append({
            "type": "prediction_alert",
            "priority": PRIORITY_CRITICAL,
            "title": "CRITICAL CVD Risk Detected",
            "message": f"ML model predicts {risk_prob:.1f}% cardiovascular disease probability. Immediate clinical review recommended.",
            "recommended_action": "Urgent cardiology referral. Comprehensive cardiac workup. Review all modifiable risk factors.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "prediction",
        })
    elif risk_category == "High":
        alerts.append({
            "type": "prediction_alert",
            "priority": PRIORITY_WARNING,
            "title": "High CVD Risk Detected",
            "message": f"ML model predicts {risk_prob:.1f}% cardiovascular disease probability.",
            "recommended_action": "Schedule cardiology evaluation. Intensify risk factor management. Consider advanced diagnostics.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "prediction",
        })

    # Low confidence alert
    if confidence < 60 and risk_prob > 30:
        alerts.append({
            "type": "prediction_alert",
            "priority": PRIORITY_INFO,
            "title": "Low Prediction Confidence",
            "message": f"Model confidence is {confidence:.1f}%. Additional data or testing may improve accuracy.",
            "recommended_action": "Collect additional diagnostic data. Consider stress testing or advanced imaging.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "prediction",
        })

    return alerts


def _check_medications(patient_data: dict, id_start: int) -> list:
    """Check for potential medication issues."""
    alerts = []
    meds = [m.lower() for m in patient_data.get("medications", [])]
    now = datetime.now().isoformat()

    # Check for dual antiplatelet + anticoagulant (bleeding risk)
    has_aspirin = any("aspirin" in m for m in meds)
    has_clopidogrel = any("clopidogrel" in m for m in meds)
    has_warfarin = any("warfarin" in m for m in meds)

    if has_aspirin and has_clopidogrel and has_warfarin:
        alerts.append({
            "type": "medication_alert",
            "priority": PRIORITY_WARNING,
            "title": "Triple Antithrombotic Therapy",
            "message": "Patient on aspirin, clopidogrel, AND warfarin. Significant bleeding risk.",
            "recommended_action": "Review necessity of triple therapy. Consider risk-benefit assessment. Monitor for signs of bleeding.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "medication",
        })

    # Check for ACE + Spironolactone (hyperkalemia risk)
    has_ace = any(m for m in meds if "lisinopril" in m or "ramipril" in m)
    has_spiro = any("spironolactone" in m for m in meds)

    if has_ace and has_spiro:
        alerts.append({
            "type": "medication_alert",
            "priority": PRIORITY_INFO,
            "title": "Hyperkalemia Risk",
            "message": "Patient on ACE inhibitor + spironolactone. Monitor potassium levels closely.",
            "recommended_action": "Check potassium level within 1 week. Ensure regular monitoring schedule.",
            "patient_id": patient_data.get("id"),
            "timestamp": now,
            "acknowledged": False,
            "category": "medication",
        })

    return alerts


def _suggest_alternatives(patient_data: dict, prediction_result: dict, id_start: int) -> list:
    """Suggest alternative diagnoses when appropriate."""
    alerts = []
    now = datetime.now().isoformat()

    if not prediction_result:
        return alerts

    risk_prob = prediction_result.get("risk_probability", 0)
    confidence = prediction_result.get("confidence", 80)

    # Only suggest alternatives when confidence is moderate or risk is borderline
    if confidence < 70 or (25 < risk_prob < 55):
        # Check for metabolic syndrome indicators
        bp = patient_data.get("trestbps", 120)
        fbs = patient_data.get("fbs", 0)
        chol = patient_data.get("chol", 200)
        bmi = patient_data.get("bmi", 25)

        metabolic_indicators = sum([
            bp >= 130,
            fbs == 1,
            chol >= 200,
            bmi >= 30,
        ])

        if metabolic_indicators >= 3:
            diag = ALTERNATIVE_DIAGNOSES["metabolic_syndrome"]
            alerts.append({
                "type": "alternative_diagnosis",
                "priority": PRIORITY_INFO,
                "title": f"Consider: {diag['condition']}",
                "message": diag["description"],
                "recommended_action": f"Recommended tests: {', '.join(diag['recommended_tests'])}",
                "patient_id": patient_data.get("id"),
                "timestamp": now,
                "acknowledged": False,
                "category": "alternative_diagnosis",
            })

        # Check for thyroid disorder indicators
        thalach = patient_data.get("thalach", 150)
        if thalach > 100 and risk_prob < 40:
            diag = ALTERNATIVE_DIAGNOSES["thyroid_disorder"]
            alerts.append({
                "type": "alternative_diagnosis",
                "priority": PRIORITY_INFO,
                "title": f"Consider: {diag['condition']}",
                "message": diag["description"],
                "recommended_action": f"Recommended tests: {', '.join(diag['recommended_tests'])}",
                "patient_id": patient_data.get("id"),
                "timestamp": now,
                "acknowledged": False,
                "category": "alternative_diagnosis",
            })

    return alerts


def _check_trends(patient_data: dict, id_start: int) -> list:
    """Check visit history for concerning trends."""
    alerts = []
    visits = patient_data.get("visit_history", [])
    now = datetime.now().isoformat()

    if len(visits) < 3:
        return alerts

    # Check BP trend
    bp_values = [v.get("systolic_bp", 120) for v in visits[-5:]]
    if len(bp_values) >= 3:
        # Check if BP is consistently rising
        increasing = all(bp_values[i] < bp_values[i + 1] for i in range(len(bp_values) - 1))
        if increasing and bp_values[-1] > 130:
            alerts.append({
                "type": "trend_alert",
                "priority": PRIORITY_WARNING,
                "title": "Rising Blood Pressure Trend",
                "message": f"Blood pressure has been consistently increasing over last {len(bp_values)} visits: {' → '.join(str(v) for v in bp_values)} mmHg.",
                "recommended_action": "Review antihypertensive regimen. Assess medication compliance. Rule out secondary hypertension.",
                "patient_id": patient_data.get("id"),
                "timestamp": now,
                "acknowledged": False,
                "category": "trend",
            })

    return alerts


def get_alert_statistics(all_alerts: list) -> dict:
    """Calculate alert statistics across all patients."""
    total = len(all_alerts)
    critical = sum(1 for a in all_alerts if a["priority"] == PRIORITY_CRITICAL)
    warnings = sum(1 for a in all_alerts if a["priority"] == PRIORITY_WARNING)
    info = sum(1 for a in all_alerts if a["priority"] == PRIORITY_INFO)
    acknowledged = sum(1 for a in all_alerts if a.get("acknowledged", False))

    # Category breakdown
    categories = {}
    for alert in all_alerts:
        cat = alert.get("category", "other")
        categories[cat] = categories.get(cat, 0) + 1

    return {
        "total": total,
        "critical": critical,
        "warning": warnings,
        "info": info,
        "acknowledged": acknowledged,
        "unacknowledged": total - acknowledged,
        "by_category": categories,
    }
