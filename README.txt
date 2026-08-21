================================================================================
CARDIOGUARD AI - CARDIOVASCULAR DISEASE PREVENTION SYSTEM (ML)
================================================================================

PROJECT OVERVIEW:
CardioGuard AI is an intelligent clinical decision support system designed to 
augment cardiovascular disease diagnosis with speed, accuracy, and personalized 
preventive care using Machine Learning.

KEY FEATURES IMPLEMENTED:
1. Aggregate Patient Data (50 Indian Patient Cohort records with EHR, Labs & Genomics)
2. Predictive Diagnosis (Trained CatBoost Classifier with 86.4% Accuracy, 97.4% Recall, 90.5% F1-Score)
3. Evidence-Based Treatment Recommendations & Guideline Protocols
4. Real-time Decision Support Alerts for vital & lab anomalies
5. Risk Stratification (Low, Moderate, High, Critical) & Preventive Care Plans
6. Clinical Admin Authentication (Username: admin / Password: admin@123)
7. Cyber-Clinical Hospital UI with Custom Shield Logo and Zero Emojis

--------------------------------------------------------------------------------
ADMIN LOGIN CREDENTIALS:
--------------------------------------------------------------------------------
Username: admin
Password: admin@123

--------------------------------------------------------------------------------
SYSTEM REQUIREMENTS:
--------------------------------------------------------------------------------
- Python 3.10+ or Python 3.12+
- Web Browser (Chrome, Edge, Firefox, Brave, Safari)
- Internet connection (for CDN fonts/scripts during initial load)

--------------------------------------------------------------------------------
STEP-BY-STEP RUN INSTRUCTIONS (HOW TO RUN):
--------------------------------------------------------------------------------

STEP 1: Open Terminal / Command Prompt / PowerShell in this folder:
   cd d:\Projects\JOB
   (or the folder where this project is extracted)

STEP 2: Install required Python dependencies:
   pip install -r requirements.txt

STEP 3: (Optional - Pre-generated) Regenerate Indian Patients / Train ML Model:
   python data/synthetic_patients.py
   python ml/train_model.py

STEP 4: Start the FastAPI Backend & Application Server:
   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

STEP 5: Open your Web Browser and navigate to:
   http://localhost:8000

STEP 6: Log in using Admin credentials:
   Username: admin
   Password: admin@123

--------------------------------------------------------------------------------
INTERACTIVE API DOCUMENTATION (SWAGGER UI):
--------------------------------------------------------------------------------
After starting the server, explore and test all REST endpoints at:
   http://localhost:8000/docs

--------------------------------------------------------------------------------
THANGLISH QUICK GUIDE (எப்படி ரன் பண்ணுவது):
--------------------------------------------------------------------------------
1. Terminal open pannitu project folder-ku ponga.
2. Dependencies install panna:
   pip install -r requirements.txt
3. Server start panna:
   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
4. Browser-la http://localhost:8000 open pannunga.
5. Login Details:
   Username: admin
   Password: admin@123
================================================================================
