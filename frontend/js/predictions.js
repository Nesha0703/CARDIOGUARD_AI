/**
 * CardioGuard AI — Clinical Risk Prediction Engine & Treatment Protocols
 */

const PredictionsPage = {
    async render() {
        const page = document.getElementById('page-predictions');
        page.innerHTML = this.renderForm();
        this.setupForm();
    },

    renderForm() {
        return `
            <div class="grid-2">
                <div class="card">
                    <div class="card-header">
                        <h3>Diagnostic Feature Input</h3>
                        <button class="btn btn-secondary btn-sm" id="pred-fill-sample" onclick="PredictionsPage.fillSample()">Load Clinical Preset</button>
                    </div>
                    <div class="card-body">
                        <div id="patient-selector" style="margin-bottom: 18px;">
                            <label class="form-label">Auto-populate from Patient Cohort</label>
                            <select class="form-input form-select" id="pred-patient-select">
                                <option value="">-- Select Patient or Enter Biomarkers Manually --</option>
                            </select>
                        </div>
                        <form id="prediction-form">
                            <div class="form-grid">
                                <div class="form-group">
                                    <label class="form-label">Age (Years)</label>
                                    <input type="number" class="form-input" id="pred-age" min="0" max="120" required placeholder="e.g. 54">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Biological Sex</label>
                                    <select class="form-input form-select" id="pred-sex" required>
                                        <option value="">Select</option>
                                        <option value="1">Male</option>
                                        <option value="0">Female</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Chest Pain Category</label>
                                    <select class="form-input form-select" id="pred-cp" required>
                                        <option value="">Select</option>
                                        <option value="0">Typical Angina (Type 0)</option>
                                        <option value="1">Atypical Angina (Type 1)</option>
                                        <option value="2">Non-Anginal Discomfort (Type 2)</option>
                                        <option value="3">Asymptomatic (Type 3)</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Resting BP (mmHg)</label>
                                    <input type="number" class="form-input" id="pred-trestbps" min="60" max="250" required placeholder="e.g. 145">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Serum Cholesterol (mg/dL)</label>
                                    <input type="number" class="form-input" id="pred-chol" min="100" max="600" required placeholder="e.g. 248">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Fasting Blood Sugar > 120 mg/dL</label>
                                    <select class="form-input form-select" id="pred-fbs" required>
                                        <option value="">Select</option>
                                        <option value="0">Normal (≤ 120 mg/dL)</option>
                                        <option value="1">Elevated (> 120 mg/dL)</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Resting ECG Results</label>
                                    <select class="form-input form-select" id="pred-restecg" required>
                                        <option value="">Select</option>
                                        <option value="0">Normal Sinus Rhythm</option>
                                        <option value="1">ST-T Wave Abnormality</option>
                                        <option value="2">Left Ventricular Hypertrophy (LVH)</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Max Heart Rate (bpm)</label>
                                    <input type="number" class="form-input" id="pred-thalach" min="40" max="220" required placeholder="e.g. 140">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Exercise-Induced Angina</label>
                                    <select class="form-input form-select" id="pred-exang" required>
                                        <option value="">Select</option>
                                        <option value="0">Absent</option>
                                        <option value="1">Present</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label class="form-label">ST Depression (Oldpeak)</label>
                                    <input type="number" class="form-input" id="pred-oldpeak" min="0" max="10" step="0.1" required placeholder="e.g. 2.2">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Peak Exercise ST Slope</label>
                                    <select class="form-input form-select" id="pred-slope" required>
                                        <option value="">Select</option>
                                        <option value="0">Downsloping</option>
                                        <option value="1">Flat</option>
                                        <option value="2">Upsloping</option>
                                    </select>
                                </div>
                                <div class="form-group">
                                    <label class="form-label">Fluoroscopy Major Vessels (0-4)</label>
                                    <input type="number" class="form-input" id="pred-ca" min="0" max="4" required placeholder="0">
                                </div>
                            </div>
                            <div class="form-group">
                                <label class="form-label">Thallium Stress Scintigraphy</label>
                                <select class="form-input form-select" id="pred-thal" required>
                                    <option value="">Select</option>
                                    <option value="1">Normal Perfusion</option>
                                    <option value="2">Fixed Defect (Prior Infarct)</option>
                                    <option value="3">Reversible Ischemia Defect</option>
                                </select>
                            </div>
                            <button type="submit" class="btn btn-primary btn-lg" style="width: 100%; margin-top: 10px;">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
                                    <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
                                </svg>
                                Execute ML Risk Inference
                            </button>
                        </form>
                    </div>
                </div>

                <div id="prediction-result-area">
                    <div class="card" style="height: 100%; display: flex; align-items: center; justify-content: center; min-height: 440px;">
                        <div class="empty-state">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
                            </svg>
                            <p>Configure clinical biomarkers and execute prediction to generate AI risk assessment.</p>
                        </div>
                    </div>
                </div>
            </div>
        `;
    },

    async setupForm() {
        try {
            const data = await App.api('/patients/');
            const select = document.getElementById('pred-patient-select');
            if (select) {
                (data.patients || []).forEach(p => {
                    const opt = document.createElement('option');
                    opt.value = p.id;
                    opt.textContent = `${p.first_name} ${p.last_name} (${p.id}) - ${p.age}y ${p.sex === 1 ? 'M' : 'F'}`;
                    select.appendChild(opt);
                });

                select.addEventListener('change', (e) => {
                    if (e.target.value) this.loadPatient(e.target.value);
                });
            }
        } catch (e) { console.log('Unable to load patient selector'); }

        const form = document.getElementById('prediction-form');
        if (form) {
            form.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.predict();
            });
        }
    },

    async loadPatient(patientId) {
        try {
            const data = await App.api(`/patients/${patientId}`);
            const p = data.patient;

            document.getElementById('pred-age').value = p.age;
            document.getElementById('pred-sex').value = p.sex;
            document.getElementById('pred-cp').value = p.cp;
            document.getElementById('pred-trestbps').value = p.trestbps;
            document.getElementById('pred-chol').value = p.chol;
            document.getElementById('pred-fbs').value = p.fbs;
            document.getElementById('pred-restecg').value = p.restecg;
            document.getElementById('pred-thalach').value = p.thalach;
            document.getElementById('pred-exang').value = p.exang;
            document.getElementById('pred-oldpeak').value = p.oldpeak;
            document.getElementById('pred-slope').value = p.slope;
            document.getElementById('pred-ca').value = p.ca;
            document.getElementById('pred-thal').value = p.thal;

            const select = document.getElementById('pred-patient-select');
            if (select) select.value = patientId;
        } catch (e) {
            console.error('Failed to populate patient data', e);
        }
    },

    fillSample() {
        document.getElementById('pred-age').value = 58;
        document.getElementById('pred-sex').value = 1;
        document.getElementById('pred-cp').value = 0;
        document.getElementById('pred-trestbps').value = 165;
        document.getElementById('pred-chol').value = 290;
        document.getElementById('pred-fbs').value = 1;
        document.getElementById('pred-restecg').value = 0;
        document.getElementById('pred-thalach').value = 110;
        document.getElementById('pred-exang').value = 1;
        document.getElementById('pred-oldpeak').value = 3.4;
        document.getElementById('pred-slope').value = 1;
        document.getElementById('pred-ca').value = 2;
        document.getElementById('pred-thal').value = 3;
    },

    async predict() {
        const payload = {
            age: parseInt(document.getElementById('pred-age').value),
            sex: parseInt(document.getElementById('pred-sex').value),
            cp: parseInt(document.getElementById('pred-cp').value),
            trestbps: parseInt(document.getElementById('pred-trestbps').value),
            chol: parseInt(document.getElementById('pred-chol').value),
            fbs: parseInt(document.getElementById('pred-fbs').value),
            restecg: parseInt(document.getElementById('pred-restecg').value),
            thalach: parseInt(document.getElementById('pred-thalach').value),
            exang: parseInt(document.getElementById('pred-exang').value),
            oldpeak: parseFloat(document.getElementById('pred-oldpeak').value),
            slope: parseInt(document.getElementById('pred-slope').value),
            ca: parseInt(document.getElementById('pred-ca').value),
            thal: parseInt(document.getElementById('pred-thal').value),
        };

        const resultArea = document.getElementById('prediction-result-area');
        resultArea.innerHTML = '<div class="card" style="height:100%;min-height:440px;display:flex;align-items:center;justify-content:center;"><div class="skeleton" style="width:190px;height:190px;border-radius:50%;"></div></div>';

        try {
            const result = await App.api('/predict/', {
                method: 'POST',
                body: JSON.stringify(payload),
            });

            this.renderResult(result);
        } catch (e) {
            resultArea.innerHTML = `<div class="card"><div class="card-body"><div class="empty-state"><p>Prediction inference failed. Verify backend services.</p></div></div></div>`;
        }
    },

    renderResult(result) {
        const riskProb = result.risk_probability;
        const riskCat = result.risk_category;
        const confidence = result.confidence;
        const riskFactors = result.risk_factors || [];
        const featureImportance = result.feature_importance || {};

        const riskColor = { Low: '#10b981', Moderate: '#f59e0b', High: '#f43f5e', Critical: '#e11d48' }[riskCat] || '#64748b';

        const radius = 80;
        const circumference = 2 * Math.PI * radius;
        const offset = circumference - (riskProb / 100) * circumference;

        const resultArea = document.getElementById('prediction-result-area');
        resultArea.innerHTML = `
            <div class="card mb-lg">
                <div class="card-header">
                    <h3>Inference Evaluation Result</h3>
                    <span style="font-size: 0.72rem; color: var(--brand-sky); font-weight: 600;">Model Confidence: ${confidence}%</span>
                </div>
                <div class="card-body">
                    <div class="risk-gauge-container">
                        <div class="risk-gauge">
                            <svg viewBox="0 0 200 200">
                                <circle cx="100" cy="100" r="${radius}" class="risk-gauge-bg"/>
                                <circle cx="100" cy="100" r="${radius}" class="risk-gauge-fill"
                                    stroke="${riskColor}"
                                    stroke-dasharray="${circumference}"
                                    stroke-dashoffset="${offset}"/>
                            </svg>
                            <div class="risk-gauge-center">
                                <div class="risk-gauge-value" style="color: ${riskColor};">${riskProb}%</div>
                                <div class="risk-gauge-label">CVD Probability</div>
                            </div>
                        </div>
                        <div style="margin-top: 14px;">${App.riskBadge(riskCat)}</div>
                        <div style="margin-top: 8px; font-size: 0.82rem; color: var(--text-secondary); text-align: center;">
                            ${result.recommendation_urgency}
                        </div>
                    </div>
                </div>
            </div>

            <!-- Contributing Clinical Factors -->
            ${riskFactors.length > 0 ? `
            <div class="card mb-lg">
                <div class="card-header"><h3>Significant Diagnostic Factors</h3></div>
                <div class="card-body" style="padding: 0;">
                    ${riskFactors.map(f => `
                        <div class="risk-factor-item">
                            <div class="risk-factor-info">
                                <div class="risk-factor-dot ${f.severity}"></div>
                                <div>
                                    <div class="risk-factor-name">${f.factor}</div>
                                    <div style="font-size: 0.72rem; color: var(--text-tertiary);">${f.detail}</div>
                                </div>
                            </div>
                            <div style="text-align: right;">
                                <div class="risk-factor-value" style="font-size: 0.88rem; font-weight: 700;">${f.value}</div>
                                <div class="risk-factor-status" style="font-size: 0.72rem; color: ${f.severity === 'high' ? 'var(--clinical-high)' : f.severity === 'moderate' ? 'var(--clinical-moderate)' : 'var(--brand-cyan)'}; font-weight: 600;">${f.status}</div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>` : ''}

            <!-- Feature Importance -->
            ${Object.keys(featureImportance).length > 0 ? `
            <div class="card">
                <div class="card-header"><h3>Feature Contribution Weights</h3></div>
                <div class="card-body">
                    <div class="chart-container" style="height: 240px;"><canvas id="pred-feature-chart"></canvas></div>
                </div>
            </div>` : ''}
        `;

        if (Object.keys(featureImportance).length > 0) {
            setTimeout(() => Charts.renderFeatureImportance('pred-feature-chart', featureImportance), 100);
        }
    },
};

/**
 * CardioGuard AI — Treatment Protocols Page
 */
const TreatmentsPage = {
    selectedPatient: null,

    async render() {
        const page = document.getElementById('page-treatments');

        let patientsHtml = '<option value="">-- Select Patient from Registry --</option>';
        try {
            const data = await App.api('/patients/');
            (data.patients || []).forEach(p => {
                patientsHtml += `<option value="${p.id}">${p.first_name} ${p.last_name} (${p.id}) - ${p.risk_category} Risk (${p.risk_probability || 0}%)</option>`;
            });
        } catch (e) {}

        page.innerHTML = `
            <div class="card mb-xl">
                <div class="card-header">
                    <h3>Select Patient for Evidence-Based Protocol Plan</h3>
                </div>
                <div class="card-body">
                    <div class="form-grid-2">
                        <div class="form-group" style="margin-bottom: 0;">
                            <label class="form-label">Patient Record</label>
                            <select class="form-input form-select" id="treatment-patient-select">${patientsHtml}</select>
                        </div>
                        <div class="form-group" style="margin-bottom: 0; display: flex; align-items: flex-end;">
                            <button class="btn btn-primary" id="load-treatments-btn" onclick="TreatmentsPage.loadSelectedPatient()">Retrieve Treatment Protocol</button>
                        </div>
                    </div>
                </div>
            </div>
            <div id="treatment-results">
                <div class="empty-state">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/>
                    </svg>
                    <p>Select a patient from the registry to generate personalized, guideline-directed medical therapies.</p>
                </div>
            </div>
        `;
    },

    loadSelectedPatient() {
        const select = document.getElementById('treatment-patient-select');
        if (select && select.value) this.loadPatient(select.value);
    },

    async loadPatient(patientId) {
        const resultsDiv = document.getElementById('treatment-results');
        resultsDiv.innerHTML = '<div class="skeleton skeleton-card" style="height:320px"></div>';

        try {
            const data = await App.api(`/treatments/${patientId}`);
            this.selectedPatient = patientId;

            const select = document.getElementById('treatment-patient-select');
            if (select) select.value = patientId;

            const recs = data.treatment_recommendations || [];
            const conditions = data.applicable_conditions || [];
            const guidelines = data.general_guidelines || [];
            const followUp = data.follow_up_schedule || {};

            resultsDiv.innerHTML = `
                <div class="card mb-lg" style="background: rgba(8, 16, 36, 0.75);">
                    <div class="card-body" style="display: flex; align-items: center; justify-content: space-around; flex-wrap: wrap; gap: 16px;">
                        <div style="text-align: center;">
                            <div style="font-size: 0.72rem; color: var(--text-tertiary); text-transform: uppercase;">Assessed Risk</div>
                            <div style="margin-top: 4px;">${App.riskBadge(data.risk_category)}</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 0.72rem; color: var(--text-tertiary); text-transform: uppercase;">Risk Probability</div>
                            <div style="font-size: 1.5rem; font-weight: 800; color: var(--brand-cyan); font-family: var(--font-heading);">${data.risk_probability}%</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 0.72rem; color: var(--text-tertiary); text-transform: uppercase;">Recommended Regimens</div>
                            <div style="font-size: 1.5rem; font-weight: 800; color: var(--text-primary); font-family: var(--font-heading);">${recs.length}</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 0.72rem; color: var(--text-tertiary); text-transform: uppercase;">Addressed Indications</div>
                            <div style="font-size: 1.5rem; font-weight: 800; color: var(--brand-sky); font-family: var(--font-heading);">${conditions.length}</div>
                        </div>
                    </div>
                </div>

                <div style="display: flex; gap: 8px; margin-bottom: 20px; flex-wrap: wrap;">
                    ${conditions.map(c => `<span class="tag" style="background: rgba(0, 240, 255, 0.08); color: var(--brand-cyan); border-color: rgba(0, 240, 255, 0.2); font-weight: 600;">${c}</span>`).join('')}
                </div>

                ${recs.map(r => `
                    <div class="treatment-card">
                        <div class="treatment-card-header">
                            <div class="treatment-name">${r.name}</div>
                            <span class="treatment-type ${(r.type || '').toLowerCase()}">${r.type}</span>
                        </div>
                        <div class="treatment-description">${r.description}</div>
                        <div class="treatment-meta">
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">Protocol Confidence</span>
                                <div style="display: flex; align-items: center; gap: 8px;">
                                    <div class="confidence-bar">
                                        <div class="confidence-fill ${r.confidence_score >= 75 ? 'high' : r.confidence_score >= 50 ? 'medium' : 'low'}"
                                             style="width: ${r.confidence_score}%;"></div>
                                    </div>
                                    <span class="treatment-meta-value">${r.confidence_score}%</span>
                                </div>
                            </div>
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">Clinical Efficacy</span>
                                <span class="treatment-meta-value">${(r.efficacy * 100).toFixed(0)}%</span>
                            </div>
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">Target Condition</span>
                                <span class="treatment-meta-value">${r.applicable_condition}</span>
                            </div>
                        </div>
                        ${r.contraindications && r.contraindications.length > 0 ? `
                        <div style="margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--border-glass);">
                            <span class="treatment-meta-label" style="color: var(--clinical-high);">Contraindications & Warnings:</span>
                            <span style="font-size: 0.8rem; color: #fca5a5; margin-left: 6px;">${r.contraindications.join(', ')}</span>
                        </div>` : ''}
                        ${r.monitoring ? `
                        <div style="margin-top: 8px;">
                            <span class="treatment-meta-label">Clinical Monitoring:</span>
                            <span style="font-size: 0.8rem; color: var(--text-secondary); margin-left: 6px;">${r.monitoring}</span>
                        </div>` : ''}
                    </div>
                `).join('')}

                <!-- Follow-up Schedule -->
                <div class="card mb-lg" style="margin-top: 20px;">
                    <div class="card-header"><h3>Recommended Follow-up Timetable</h3></div>
                    <div class="card-body">
                        <div class="detail-grid">
                            <div class="detail-item">
                                <div class="detail-item-label">Next OPD Review</div>
                                <div class="detail-item-value">${followUp.next_visit || 'Routine'}</div>
                            </div>
                            <div class="detail-item">
                                <div class="detail-item-label">Required Laboratory Panels</div>
                                <div class="detail-item-value" style="font-size: 0.82rem;">${followUp.labs || 'Standard lipid and renal panels'}</div>
                            </div>
                            <div class="detail-item">
                                <div class="detail-item-label">Cardiovascular Imaging</div>
                                <div class="detail-item-value" style="font-size: 0.82rem;">${followUp.imaging || 'Echocardiography as indicated'}</div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Guidelines -->
                <div class="card">
                    <div class="card-header"><h3>Guideline-Directed Clinical Directives</h3></div>
                    <div class="card-body">
                        <ul style="list-style: square; padding-left: 20px; color: var(--text-secondary); font-size: 0.82rem; line-height: 1.8;">
                            ${guidelines.map(g => `<li>${g}</li>`).join('')}
                        </ul>
                    </div>
                </div>
            `;
        } catch (e) {
            resultsDiv.innerHTML = `<div class="empty-state"><p>Unable to retrieve treatment protocols.</p></div>`;
        }
    },
};
