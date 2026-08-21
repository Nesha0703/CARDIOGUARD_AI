/**
 * CardioGuard AI — Indian Patient Registry & Long-term Records
 */

const PatientsPage = {
    currentFilter: 'all',

    async render() {
        const page = document.getElementById('page-patients');
        page.innerHTML = '<div class="skeleton skeleton-card" style="height:520px"></div>';

        const data = await App.api('/patients/');
        App.patientsData = data.patients;
        this.renderPatientList(data.patients);
    },

    renderPatientList(patients) {
        const page = document.getElementById('page-patients');

        const riskCounts = { all: patients.length, Low: 0, Moderate: 0, High: 0, Critical: 0 };
        patients.forEach(p => { if (riskCounts[p.risk_category] !== undefined) riskCounts[p.risk_category]++; });

        page.innerHTML = `
            <div class="filter-bar">
                <button class="filter-chip active" data-filter="all" id="filter-all">All Patients (${riskCounts.all})</button>
                <button class="filter-chip" data-filter="Low" id="filter-low">Low Risk (${riskCounts.Low})</button>
                <button class="filter-chip" data-filter="Moderate" id="filter-moderate">Moderate Risk (${riskCounts.Moderate})</button>
                <button class="filter-chip" data-filter="High" id="filter-high">High Risk (${riskCounts.High})</button>
                <button class="filter-chip" data-filter="Critical" id="filter-critical">Critical Risk (${riskCounts.Critical})</button>
                <div style="margin-left: auto;">
                    <input type="text" class="form-input" placeholder="Search by name, ID or city..." id="patient-search"
                        style="width: 260px; padding: 7px 14px; font-size: 0.82rem;">
                </div>
            </div>

            <div class="card">
                <div class="card-body" style="padding: 0;">
                    <table class="data-table" id="patients-table">
                        <thead>
                            <tr>
                                <th>Patient Name & ID</th>
                                <th>Age & Sex</th>
                                <th>Blood Group</th>
                                <th>Clinical Conditions</th>
                                <th>Risk Category</th>
                                <th>Risk Score</th>
                                <th>Active Alerts</th>
                                <th>Registered Date</th>
                            </tr>
                        </thead>
                        <tbody id="patients-tbody">
                            ${this.renderRows(patients)}
                        </tbody>
                    </table>
                </div>
            </div>
        `;

        document.querySelectorAll('.filter-chip').forEach(chip => {
            chip.addEventListener('click', () => {
                document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
                chip.classList.add('active');
                this.currentFilter = chip.dataset.filter;
                this.applyFilters();
            });
        });

        const searchInput = document.getElementById('patient-search');
        if (searchInput) {
            searchInput.addEventListener('input', () => this.applyFilters());
        }
    },

    renderRows(patients) {
        if (patients.length === 0) {
            return '<tr><td colspan="8"><div class="empty-state"><p>No patient records matching the selected criteria.</p></div></td></tr>';
        }

        return patients.map(p => `
            <tr onclick="PatientsPage.showDetail('${p.id}')">
                <td>
                    <div class="patient-row-name">
                        <div class="patient-avatar ${p.sex === 1 ? 'male' : 'female'}">${p.first_name[0]}${p.last_name[0]}</div>
                        <div>
                            <div class="patient-name">${p.first_name} ${p.last_name}</div>
                            <div class="patient-id">${p.id}</div>
                        </div>
                    </div>
                </td>
                <td>${p.age} <span class="gender-tag">${p.sex === 1 ? 'M' : 'F'}</span></td>
                <td><span class="tag">${p.blood_type}</span></td>
                <td>
                    ${(p.conditions || []).slice(0, 2).map(c => `<span class="tag" style="margin-right:4px;">${c}</span>`).join('')}
                    ${(p.conditions || []).length > 2 ? `<span class="tag">+${p.conditions.length - 2}</span>` : ''}
                </td>
                <td>${App.riskBadge(p.risk_category)}</td>
                <td style="font-weight: 700; color: ${this.riskColor(p.risk_category)}; font-family: var(--font-heading);">
                    ${p.risk_probability != null ? p.risk_probability + '%' : '—'}
                </td>
                <td>${p.alerts_count > 0 ? `<span class="priority-badge ${p.alerts_count > 3 ? 'critical' : 'warning'}">${p.alerts_count}</span>` : '<span style="color: var(--text-tertiary);">0</span>'}</td>
                <td style="color: var(--text-tertiary); font-size: 0.76rem;">${App.formatDate(p.registered_date)}</td>
            </tr>
        `).join('');
    },

    riskColor(category) {
        return { Low: '#10b981', Moderate: '#f59e0b', High: '#f43f5e', Critical: '#e11d48' }[category] || '#64748b';
    },

    applyFilters() {
        let filtered = App.patientsData || [];

        if (this.currentFilter !== 'all') {
            filtered = filtered.filter(p => p.risk_category === this.currentFilter);
        }

        const searchVal = (document.getElementById('patient-search')?.value || '').toLowerCase();
        if (searchVal) {
            filtered = filtered.filter(p =>
                p.first_name.toLowerCase().includes(searchVal) ||
                p.last_name.toLowerCase().includes(searchVal) ||
                p.id.toLowerCase().includes(searchVal) ||
                (p.address && p.address.toLowerCase().includes(searchVal))
            );
        }

        const tbody = document.getElementById('patients-tbody');
        if (tbody) tbody.innerHTML = this.renderRows(filtered);
    },

    search(query) {
        const searchInput = document.getElementById('patient-search');
        if (searchInput) {
            searchInput.value = query;
            this.applyFilters();
        }
    },

    async showDetail(patientId) {
        const data = await App.api(`/patients/${patientId}`);
        const patient = data.patient;
        const prediction = data.prediction;
        const stratification = data.stratification;

        const sexLabel = patient.sex === 1 ? 'Male' : 'Female';
        const riskProb = prediction ? prediction.risk_probability : null;
        const riskCat = prediction ? prediction.risk_category : 'Unknown';
        const riskColor = this.riskColor(riskCat);

        const riskFactors = prediction ? (prediction.risk_factors || []) : [];
        const riskFactorsHtml = riskFactors.length > 0 ? riskFactors.map(f => `
            <div class="risk-factor-item">
                <div class="risk-factor-info">
                    <div class="risk-factor-dot ${f.severity}"></div>
                    <div>
                        <div class="risk-factor-name">${f.factor}</div>
                        <div style="font-size: 0.74rem; color: var(--text-tertiary);">${f.detail}</div>
                    </div>
                </div>
                <div style="text-align: right;">
                    <div class="risk-factor-value" style="font-size: 0.88rem; font-weight: 700; color: var(--text-primary);">${f.value}</div>
                    <div class="risk-factor-status" style="font-size: 0.72rem; font-weight: 600; color: ${f.severity === 'high' ? 'var(--clinical-high)' : f.severity === 'moderate' ? 'var(--clinical-moderate)' : 'var(--brand-cyan)'};">${f.status}</div>
                </div>
            </div>
        `).join('') : '<div class="empty-state"><p>No significant clinical risk factors identified in baseline evaluation.</p></div>';

        const genomicsHtml = (patient.genomic_markers || []).map(g => `
            <div class="detail-item">
                <div class="detail-item-label">${g.gene} — ${g.variant}</div>
                <div class="detail-item-value" style="font-size: 0.82rem; font-weight: 500;">${g.risk}</div>
            </div>
        `).join('');

        const labs = patient.lab_results || {};
        const labHtml = Object.entries(labs).map(([key, value]) => `
            <div class="detail-item">
                <div class="detail-item-label">${key.replace(/_/g, ' ')}</div>
                <div class="detail-item-value">${value}</div>
            </div>
        `).join('');

        const stratHtml = stratification ? `
            <div class="detail-section">
                <div class="detail-section-title">Clinical Preventive Care Protocol</div>
                <div style="margin-bottom: 12px; display: flex; gap: 8px; flex-wrap: wrap;">
                    <span class="tag">Follow-up Interval: ${stratification.monitoring_interval}</span>
                    <span class="tag">Cohort Trend: ${stratification.risk_trend?.direction || 'stable'}</span>
                </div>
                <ul style="list-style: square; padding-left: 20px; color: var(--text-secondary); font-size: 0.82rem; line-height: 1.8;">
                    ${(stratification.preventive_measures || []).map(m => `<li>${m}</li>`).join('')}
                </ul>
            </div>
        ` : '';

        const content = `
            <div style="display: flex; align-items: center; gap: 18px; margin-bottom: 24px; padding-bottom: 18px; border-bottom: 1px solid var(--border-glass);">
                <div class="patient-avatar ${patient.sex === 1 ? 'male' : 'female'}" style="width: 58px; height: 58px; font-size: 1.1rem; font-weight: 800;">
                    ${patient.first_name[0]}${patient.last_name[0]}
                </div>
                <div style="flex: 1;">
                    <h3 style="font-size: 1.3rem; margin-bottom: 4px; color: var(--text-primary);">${patient.first_name} ${patient.last_name}</h3>
                    <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 6px;">
                        <span class="tag" style="color: var(--brand-cyan); font-weight: 700;">${patient.id}</span>
                        <span class="tag">${patient.insurance_id}</span>
                        <span class="tag">${sexLabel}, ${patient.age} Yrs</span>
                        <span class="tag">Blood Group: ${patient.blood_type}</span>
                        <span class="tag">${patient.smoking_status}</span>
                        <span class="tag">BMI: ${patient.bmi}</span>
                    </div>
                    <div style="font-size: 0.76rem; color: var(--text-tertiary);">
                        ${patient.address} &nbsp;|&nbsp; ${patient.phone} &nbsp;|&nbsp; ${patient.email}
                    </div>
                </div>
                <div style="text-align: center; padding: 12px 18px; background: rgba(8, 16, 36, 0.6); border: 1px solid var(--border-glass); border-radius: var(--radius-md);">
                    ${riskProb !== null ? `
                        <div style="font-size: 1.7rem; font-weight: 800; color: ${riskColor}; font-family: var(--font-heading);">${riskProb}%</div>
                        ${App.riskBadge(riskCat)}
                    ` : '<span class="tag">Pending Evaluation</span>'}
                </div>
            </div>

            <!-- Risk Factors -->
            <div class="detail-section">
                <div class="detail-section-title">Clinical Risk Assessment Biomarkers</div>
                <div class="card" style="margin-bottom: 16px;">
                    <div class="card-body" style="padding: 0;">${riskFactorsHtml}</div>
                </div>
            </div>

            <!-- Vitals Chart -->
            ${(patient.visit_history || []).length > 0 ? `
            <div class="detail-section">
                <div class="detail-section-title">Longitudinal Biometric & Vitals Profile</div>
                <div class="card">
                    <div class="card-body">
                        <div class="chart-container" style="height: 220px;"><canvas id="modal-vitals-chart"></canvas></div>
                    </div>
                </div>
            </div>` : ''}

            <!-- Lab Results -->
            <div class="detail-section">
                <div class="detail-section-title">Diagnostic Laboratory Panels</div>
                <div class="detail-grid">${labHtml}</div>
            </div>

            <!-- Genomic Markers -->
            ${genomicsHtml ? `
            <div class="detail-section">
                <div class="detail-section-title">South Asian Genomic Risk Markers</div>
                <div class="detail-grid">${genomicsHtml}</div>
            </div>` : ''}

            <!-- Pharmacotherapy -->
            <div class="detail-section">
                <div class="detail-section-title">Active Pharmacotherapy Regimen</div>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                    ${(patient.medications || []).map(m => `<span class="tag" style="background: rgba(0, 240, 255, 0.05); color: var(--brand-sky);">${m}</span>`).join('')}
                    ${(patient.medications || []).length === 0 ? '<span class="tag">No active medications</span>' : ''}
                </div>
            </div>

            <!-- Diagnosed Conditions -->
            <div class="detail-section">
                <div class="detail-section-title">Documented Comorbidities</div>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                    ${(patient.conditions || []).map(c => `<span class="tag" style="background: rgba(244, 63, 94, 0.06); color: #fda4af;">${c}</span>`).join('')}
                    ${(patient.conditions || []).length === 0 ? '<span class="tag">None documented</span>' : ''}
                </div>
            </div>

            ${stratHtml}

            <!-- Action Controls -->
            <div style="display: flex; gap: 12px; margin-top: 24px; padding-top: 18px; border-top: 1px solid var(--border-glass);">
                <button class="btn btn-primary" onclick="App.closeModal(); App.navigateTo('predictions'); setTimeout(() => PredictionsPage.loadPatient('${patient.id}'), 200);">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    Run Risk Simulation
                </button>
                <button class="btn btn-secondary" onclick="App.closeModal(); App.navigateTo('treatments'); setTimeout(() => TreatmentsPage.loadPatient('${patient.id}'), 200);">
                    View Treatment Plan
                </button>
                <button class="btn btn-secondary" onclick="App.closeModal(); App.navigateTo('alerts');">
                    Inspect Alerts
                </button>
            </div>
        `;

        App.openModal(`Patient Medical Profile: ${patient.first_name} ${patient.last_name}`, content);

        if ((patient.visit_history || []).length > 0) {
            setTimeout(() => Charts.renderVitalsChart('modal-vitals-chart', patient.visit_history), 100);
        }
    },
};
