# CardioGuard AI — Project Setup & Run Guide (Thanglish Guide)

Intha document la CardioGuard AI Medical Project ah unga system la epadi step-by-step ah run panrathu nu simple Thanglish la explain pannirukom.

---

## 1. Project Overview & Features

Intha project oru **Cardiovascular Disease Prevention System using Machine Learning**.

* **Admin Login Authentication**: Secure hospital admin access (`admin` / `admin@123`)
* **Shield Logo & Cyan Theme**: Cyber-clinical hospital UI matching the custom shield logo
* **Zero Emojis**: 100% professional hospital and medical grade design
* **50 Indian Patient Records**: Real Indian names (Rajesh Sharma, Priya Patel, Aarav Verma, etc.), ABHA Health IDs, Indian addresses & phone numbers
* **ML Prediction Engine**: Trained on UCI Heart Disease dataset using CatBoost Classifier & Ensembles (Accuracy: ~86.4%, Recall: ~97.4%, F1-Score: ~90.5%)
* **Treatment Recommendations**: Guideline-directed clinical protocols & contraindications
* **Decision Support Alerts**: Real-time vital & lab anomaly detection

---

## 2. Requirements & Prerequisites

Unga system la **Python 3.10+ or Python 3.12+** install aagi irukanum.

Dependencies list (`requirements.txt`):
* `fastapi`
* `uvicorn[standard]`
* `scikit-learn`
* `pandas`
* `numpy`
* `joblib`
* `pydantic`
* `catboost`

---

## 3. Step-by-Step Run Instructions (Epadi Run Panrathu?)

### Step 1: Terminal / Command Prompt Open Pannunga
VS Code terminal or PowerShell open pannitu project directory ku ponga:

```powershell
cd d:\Projects\JOB
```

---

### Step 2: Python Dependencies Install Pannunga
Ellam libraries install panna intha command run pannunga:

```powershell
pip install -r requirements.txt
```

---

### Step 3: (First Time Only) Indian Patient Data Generate Panna
Indian patient dataset create panna intha command run pannunga:

```powershell
python data/synthetic_patients.py
```
> Output: `Generated 50 synthetic Indian patients -> D:\Projects\JOB\data\patients.json`

---

### Step 4: (First Time Only) Machine Learning Model Train Panna
ML Model train panni save panna intha command run pannunga:

```powershell
python ml/train_model.py
```
> Ithu run aagi **CatBoost Classifier (86.4% Accuracy, 97.4% Recall, 90.5% F1-Score)** ah `models/cvd_model.pkl` la save pannum.

---

### Step 5: Backend Server Start Panna
FastAPI backend and Frontend server ah start panna intha command run pannunga:

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Terminal la intha message varum:
```text
============================================================
CVD PREVENTION SYSTEM - Starting up...
============================================================
CVD Prediction model loaded successfully.
[OK] Patient data loaded
[OK] ML model loaded
[OK] Alert engine initialized
============================================================
System ready. Dashboard: http://localhost:8000
API docs: http://localhost:8000/docs
============================================================
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

### Step 6: Browser Open Pannunga
Browser la intha URL open pannunga:

**http://localhost:8000**

---

### Step 7: Admin Login Details
Login screen open aagum:

* **Clinical Username**: `admin`
* **Security Password**: `admin@123`

Button: **"Authenticate & Access System"** click pannunga. Ungalukku main hospital dashboard open aagidum!

---

## 4. Modules Walkthrough (Ullae Enna Enna Iruku?)

1. **Clinical Dashboard (`#dashboard`)**:
   * Total Patients, High-Risk Cases, Model Accuracy (~86.4%), Active Clinical Alerts
   * Risk Distribution Donut Chart & Model Validation Radar
   * High-Risk Indian Patient Priority List & Unresolved Alerts

2. **Patient Registry (`#patients`)**:
   * Search by Indian name, ID, or city
   * Filter by Low, Moderate, High, Critical Risk
   * Patient click panna full medical profile modal open aagum (Biometric charts, Lab results, South Asian genomic markers, Active medications, Preventive protocols)

3. **Risk Prediction Engine (`#predictions`)**:
   * "Load Clinical Preset" click pannalam or dropdown la irunthu Indian patient choose pannalam
   * "Execute ML Risk Inference" click panna circular animated risk gauge + biomarker importance instant ah calculate aagum

4. **Treatment Protocols (`#treatments`)**:
   * Patient select pannitu "Retrieve Treatment Protocol" click panna evidence-based pharmacological and lifestyle treatment plans display aagum

5. **Clinical Alerts (`#alerts`)**:
   * Critical, Warning, and Informational alerts with "Acknowledge & Sign" workflow

6. **Model Diagnostics (`#analytics`)**:
   * CatBoost Classifier validation metrics (Accuracy, Recall, Precision, F1-Score, ROC-AUC, 5-Fold Cross-Validation)
   * Biomarker contribution weights & feature importance

---

## 5. API Documentation (Swagger UI)

Interactive Backend API test panna:
**http://localhost:8000/docs**
