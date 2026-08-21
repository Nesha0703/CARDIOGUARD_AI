"""
Synthetic Indian Patient Data Generator
Generates realistic Indian patient records for CardioGuard AI hospital system.
"""

import random
import json
import os
from datetime import datetime, timedelta

random.seed(42)

FIRST_NAMES_MALE = [
    "Rajesh", "Aarav", "Vikram", "Arjun", "Aditya", "Rohan", "Suresh", "Manoj",
    "Deepak", "Rahul", "Sanjay", "Amit", "Pradeep", "Alok", "Nikhil", "Karthik",
    "Sunil", "Anand", "Vivek", "Harish", "Ramesh", "Tarun", "Vijay", "Sachin",
    "Gaurav", "Manish", "Abhishek", "Devendra", "Praveen", "Ashok"
]

FIRST_NAMES_FEMALE = [
    "Priya", "Ananya", "Sneha", "Pooja", "Kavita", "Deepa", "Sunita", "Neha",
    "Ritu", "Meera", "Shweta", "Divya", "Lakshmi", "Radhika", "Preeti", "Swati",
    "Rekha", "Anjali", "Geeta", "Shilpa", "Rashmi", "Vandana", "Aarti", "Tanvi",
    "Nandini", "Pallavi", "Smita", "Usha", "Kalyani", "Indira"
]

LAST_NAMES = [
    "Sharma", "Patel", "Verma", "Gupta", "Iyer", "Reddy", "Kumar", "Singh",
    "Joshi", "Nair", "Chatterjee", "Kulkarni", "Deshmukh", "Rao", "Menon", "Pillai",
    "Agarwal", "Mukherjee", "Das", "Banerjee", "Sen", "Bhat", "Hegde", "Chauhan",
    "Mehta", "Chopra", "Bose", "Saxena", "Mishra", "Pandey"
]

BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

INDIAN_CITIES = [
    {"city": "Mumbai", "state": "Maharashtra", "prefix": "MH"},
    {"city": "Bengaluru", "state": "Karnataka", "prefix": "KA"},
    {"city": "New Delhi", "state": "Delhi", "prefix": "DL"},
    {"city": "Hyderabad", "state": "Telangana", "prefix": "TS"},
    {"city": "Chennai", "state": "Tamil Nadu", "prefix": "TN"},
    {"city": "Pune", "state": "Maharashtra", "prefix": "MH"},
    {"city": "Kolkata", "state": "West Bengal", "prefix": "WB"},
    {"city": "Ahmedabad", "state": "Gujarat", "prefix": "GJ"},
    {"city": "Jaipur", "state": "Rajasthan", "prefix": "RJ"},
    {"city": "Kochi", "state": "Kerala", "prefix": "KL"},
    {"city": "Chandigarh", "state": "Punjab", "prefix": "PB"},
    {"city": "Lucknow", "state": "Uttar Pradesh", "prefix": "UP"}
]

STREETS = [
    "MG Road", "Brigade Road", "Park Street", "Linking Road", "Anna Salai",
    "FC Road", "Civil Lines", "Banjara Hills", "Indiranagar", "Salt Lake Sector V",
    "Jayanagar 4th Block", "Connaught Place", "Alkapuri", "Malabar Hill", "Vasant Kunj"
]

MEDICATIONS = [
    "Aspirin 75mg", "Atorvastatin 20mg", "Telmisartan 40mg", "Metoprolol Succinate 50mg",
    "Amlodipine 5mg", "Metformin 500mg SR", "Clopidogrel 75mg", "Rosuvastatin 10mg",
    "Losartan 50mg", "Torsemide 10mg", "Spironolactone 25mg", "Carvedilol 6.25mg",
    "Ramipril 5mg", "Hydrochlorothiazide 12.5mg", "Glimepiride 1mg"
]

CONDITIONS = [
    "Hypertension", "Type 2 Diabetes Mellitus", "Dyslipidemia", "Atrial Fibrillation",
    "Coronary Artery Disease", "Ischemic Heart Disease", "Metabolic Syndrome", "Chronic Kidney Disease",
    "Obstructive Sleep Apnea", "Peripheral Vascular Disease"
]

ALLERGIES = [
    "Penicillin", "Sulphonamides", "Aspirin", "NSAIDs", "Codeine",
    "ACE Inhibitors", "Statins", "No Known Drug Allergies (NKDA)"
]

GENOMIC_MARKERS = [
    {"gene": "APOE", "variant": "epsilon-4/epsilon-4", "risk": "High cardiovascular atherosclerosis risk"},
    {"gene": "LDLR", "variant": "rs688", "risk": "Familial hypercholesterolemia predisposition"},
    {"gene": "ACE", "variant": "I/D polymorphism", "risk": "Essential hypertension susceptibility"},
    {"gene": "MTHFR", "variant": "C677T", "risk": "Hyperhomocysteinemia & endothelial risk"},
    {"gene": "TCF7L2", "variant": "rs7903146", "risk": "Cardiometabolic & diabetic predisposition"},
    {"gene": "PCSK9", "variant": "R46L", "risk": "Protective low LDL phenotype"},
    {"gene": "9p21.3", "variant": "rs1333049", "risk": "South Asian early CAD susceptibility locus"},
    {"gene": "LPA", "variant": "rs10455872", "risk": "Elevated Lipoprotein(a) cardiovascular risk"},
    {"gene": "NOS3", "variant": "G894T", "risk": "Coronary vasospasm & endothelial dysfunction"},
    {"gene": "MYBPC3", "variant": "25-bp deletion", "risk": "South Asian specific cardiomyopathy risk"}
]


def generate_patient(patient_id):
    """Generate a single synthetic Indian patient record."""
    sex = random.choice([0, 1])  # 0=female, 1=male
    age = random.randint(28, 78)

    if sex == 1:
        first_name = random.choice(FIRST_NAMES_MALE)
    else:
        first_name = random.choice(FIRST_NAMES_FEMALE)

    last_name = random.choice(LAST_NAMES)
    loc = random.choice(INDIAN_CITIES)
    street = random.choice(STREETS)

    # Generate realistic vitals based on age and clinical factors
    is_high_risk = random.random() < 0.38

    if is_high_risk:
        trestbps = random.randint(140, 195)
        chol = random.randint(235, 390)
        thalach = random.randint(95, 150)
        fbs = 1 if random.random() < 0.65 else 0
        oldpeak = round(random.uniform(1.6, 4.8), 1)
        cp = random.choice([0, 0, 1, 2])
        exang = 1 if random.random() < 0.65 else 0
        ca = random.randint(1, 3)
        thal = random.choice([2, 3, 3])
        num_conditions = random.randint(2, 5)
        num_meds = random.randint(3, 6)
    else:
        trestbps = random.randint(105, 138)
        chol = random.randint(155, 225)
        thalach = random.randint(142, 198)
        fbs = 1 if random.random() < 0.15 else 0
        oldpeak = round(random.uniform(0.0, 1.4), 1)
        cp = random.choice([1, 2, 3])
        exang = 1 if random.random() < 0.12 else 0
        ca = 0 if random.random() < 0.85 else 1
        thal = random.choice([1, 2, 2])
        num_conditions = random.randint(0, 2)
        num_meds = random.randint(0, 2)

    restecg = random.choice([0, 1, 1, 2])
    slope = random.choice([0, 1, 2])

    patient_conditions = random.sample(CONDITIONS, min(num_conditions, len(CONDITIONS)))
    patient_meds = random.sample(MEDICATIONS, min(num_meds, len(MEDICATIONS)))
    patient_allergies = random.sample(ALLERGIES, random.randint(1, 2))
    patient_genomics = random.sample(GENOMIC_MARKERS, random.randint(1, 3))

    # Generate historical records
    visits = []
    num_visits = random.randint(3, 7)
    base_date = datetime(2026, 8, 15)

    for i in range(num_visits):
        visit_date = base_date - timedelta(days=random.randint(i * 35, (i + 1) * 60))
        visit_bp_sys = trestbps + random.randint(-12, 14)
        visit_bp_dia = random.randint(68, 96)
        visit_hr = thalach + random.randint(-15, 12)
        visit_chol = chol + random.randint(-18, 18)

        visits.append({
            "date": visit_date.strftime("%Y-%m-%d"),
            "systolic_bp": visit_bp_sys,
            "diastolic_bp": visit_bp_dia,
            "heart_rate": max(55, min(195, visit_hr)),
            "cholesterol": visit_chol,
            "weight_kg": round(random.uniform(52, 94), 1),
            "notes": random.choice([
                "Cardiology OPD Follow-up", "Preventive Health Assessment",
                "Lipid Profile & BP Evaluation", "Post-Stress Test Review",
                "Glycemic & CV Risk Assessment", "Routine Clinical Monitoring",
                "Titration of Antihypertensive Regimen", "Annual Comprehensive Checkup"
            ])
        })

    visits.sort(key=lambda x: x["date"])

    # Laboratory measurements
    lab_results = {
        "total_cholesterol": chol,
        "ldl": random.randint(70, 195),
        "hdl": random.randint(32, 65),
        "triglycerides": random.randint(90, 320),
        "fasting_glucose": random.randint(75, 185) if fbs else random.randint(72, 108),
        "hba1c": round(random.uniform(5.8, 9.4) if fbs else random.uniform(4.8, 5.6), 1),
        "creatinine": round(random.uniform(0.7, 1.7), 1),
        "egfr": random.randint(50, 115),
        "bnp": random.randint(120, 520) if is_high_risk else random.randint(15, 85),
        "troponin": round(random.uniform(0.005, 0.035) if not is_high_risk else random.uniform(0.04, 0.22), 3),
        "crp": round(random.uniform(0.4, 2.5) if not is_high_risk else random.uniform(2.8, 11.5), 1),
    }

    # Indian phone number and ABHA Health ID
    phone_number = f"+91 {random.choice([98, 99, 97, 94, 91, 88])}{random.randint(1000, 9999)} {random.randint(1000, 9999)}"
    abha_id = f"ABHA-{loc['prefix']}-{random.randint(100000, 999999)}"

    return {
        "id": patient_id,
        "first_name": first_name,
        "last_name": last_name,
        "age": age,
        "sex": sex,
        "blood_type": random.choice(BLOOD_TYPES),
        "email": f"{first_name.lower()}.{last_name.lower()}@medmail.in",
        "phone": phone_number,
        "address": f"Flat {random.randint(101, 904)}, {street}, {loc['city']}, {loc['state']}",
        "insurance_id": abha_id,
        "cp": cp,
        "trestbps": trestbps,
        "chol": chol,
        "fbs": fbs,
        "restecg": restecg,
        "thalach": thalach,
        "exang": exang,
        "oldpeak": oldpeak,
        "slope": slope,
        "ca": ca,
        "thal": thal,
        "conditions": patient_conditions,
        "medications": patient_meds,
        "allergies": patient_allergies,
        "genomic_markers": patient_genomics,
        "lab_results": lab_results,
        "visit_history": visits,
        "smoking_status": random.choice(["Non-Smoker", "Former Smoker", "Active Smoker"]),
        "bmi": round(random.uniform(19.5, 34.5), 1),
        "family_history_cvd": random.choice([True, False, True]),
        "exercise_frequency": random.choice(["Sedentary", "Light Walking (1-2x/week)", "Moderate Exercise (3-4x/week)", "Active (5+ days/week)"]),
        "registered_date": (base_date - timedelta(days=random.randint(45, 850))).strftime("%Y-%m-%d"),
    }


def generate_all_patients(n=50):
    """Generate n synthetic Indian patient records."""
    patients = []
    for i in range(1, n + 1):
        patient_id = f"CG-IN-{i:04d}"
        patients.append(generate_patient(patient_id))
    return patients


if __name__ == "__main__":
    patients = generate_all_patients(50)
    output_path = os.path.join(os.path.dirname(__file__), "patients.json")
    with open(output_path, "w") as f:
        json.dump(patients, f, indent=2)
    print(f"Generated {len(patients)} synthetic Indian patients -> {output_path}")
