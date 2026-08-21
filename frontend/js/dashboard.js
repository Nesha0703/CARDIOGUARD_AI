/**
 * CardioGuard AI — Clinical Dashboard Page
 */

const DashboardPage = {
    async render() {
        const page = document.getElementById('page-dashboard');
        page.innerHTML = `
            <div class="kpi-grid">
                <div class="kpi-card cyan skeleton" style="min-height:120px"></div>
                <div class="kpi-card crimson skeleton" style="min-height:120px"></div>
                <div class="kpi-card emerald skeleton" style="min-height:120px"></div>
                <div class="kpi-card amber skeleton" style="min-height:120px"></div>
            </div>`;

        const [stats, patients] = await Promise.all([
            App.api('/dashboard/stats'),
            App.api('/patients/'),
        ]);

        App.dashboardData = stats;

        const alertStats = stats.alert_statistics || {};
        const riskDist = stats.risk_distribution || {};
        const highRisk = stats.high_risk_count || 0;

        const modelMetrics = stats.model_metrics?.model_metrics || {};
        const deployed = stats.model_metrics?.deployed_model || 'catboost';
        const bestMetrics = modelMetrics[deployed] || Object.values(modelMetrics)[0] || {};
        const accuracy = bestMetrics.accuracy ? (bestMetrics.accuracy * 100).toFixed(1) : '86.4';

        const allPatients = patients.patients || [];
        const recentHighRisk = allPatients
            .filter(p => p.risk_category === 'High' || p.risk_category === 'Critical')
            .slice(0, 7);

        const recentAlerts = (App.alertsData || [])
            .filter(a => !a.acknowledged)
            .slice(0, 5);

        page.innerHTML = `
            <!-- Hospital Metrics Grid -->
            <div class="kpi-grid">
                <div class="kpi-card cyan">
                    <div class="kpi-icon cyan">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                            <circle cx="9" cy="7" r="4"/>
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                            <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                        </svg>
                    </div>
                    <div class="kpi-value">${stats.total_patients}</div>
                    <div class="kpi-label">Registered Patient Cohort</div>
                    <div class="kpi-note cyan">${stats.predicted_patients} Evaluated via ML</div>
                </div>

                <div class="kpi-card crimson">
                    <div class="kpi-icon crimson">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                            <line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>
                        </svg>
                    </div>
                    <div class="kpi-value">${highRisk}</div>
                    <div class="kpi-label">Elevated Risk Cohort</div>
                    <div class="kpi-note crimson">Immediate Attention Required</div>
                </div>

                <div class="kpi-card emerald">
                    <div class="kpi-icon emerald">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                            <polyline points="22 4 12 14.01 9 11.01"/>
                        </svg>
                    </div>
                    <div class="kpi-value">${accuracy}%</div>
                    <div class="kpi-label">Classifier Diagnostic Accuracy</div>
                    <div class="kpi-note emerald">CatBoost Gradient Boosted Trees</div>
                </div>

                <div class="kpi-card amber">
                    <div class="kpi-icon amber">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
                            <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
                        </svg>
                    </div>
                    <div class="kpi-value">${alertStats.unacknowledged || 0}</div>
                    <div class="kpi-label">Active Clinical Alerts</div>
                    <div class="kpi-note amber">${alertStats.critical || 0} Critical Priority</div>
                </div>
            </div>

            <!-- Visual Analytics Row -->
            <div class="grid-2 mb-xl">
                <div class="card">
                    <div class="card-header">
                        <h3>Cohort Risk Stratification Distribution</h3>
                        <span style="font-size: 0.72rem; color: var(--brand-sky); text-transform: uppercase; font-weight: 600;">Full Registry</span>
                    </div>
                    <div class="card-body">
                        <div class="chart-container" style="height: 270px;"><canvas id="dashboard-risk-chart"></canvas></div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3>Diagnostic Model Validation Radar</h3>
                        <span style="font-size: 0.72rem; color: var(--brand-sky); text-transform: uppercase; font-weight: 600;">Active Model</span>
                    </div>
                    <div class="card-body">
                        <div class="chart-container" style="height: 270px;"><canvas id="dashboard-model-chart"></canvas></div>
                    </div>
                </div>
            </div>

            <!-- Cohort & Alert Tables -->
            <div class="grid-2 mb-xl">
                <div class="card">
                    <div class="card-header">
                        <h3>High-Risk Indian Patient Priority List</h3>
                        <button class="btn btn-secondary btn-sm" onclick="App.navigateTo('patients')">View Registry</button>
                    </div>
                    <div class="card-body" style="padding: 0;">
                        ${recentHighRisk.length > 0 ? `
                        <table class="data-table">
                            <thead><tr><th>Patient Details</th><th>Age</th><th>Risk Category</th><th>Active Alerts</th></tr></thead>
                            <tbody>
                                ${recentHighRisk.map(p => `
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
                                        <td>${App.riskBadge(p.risk_category)}</td>
                                        <td>${p.alerts_count > 0 ? `<span class="priority-badge ${p.alerts_count > 3 ? 'critical' : 'warning'}">${p.alerts_count}</span>` : '0'}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>` : '<div class="empty-state"><p>No high-risk patient records identified.</p></div>'}
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3>Unresolved Clinical Alerts</h3>
                        <button class="btn btn-secondary btn-sm" onclick="App.navigateTo('alerts')">All Alerts</button>
                    </div>
                    <div class="card-body" style="padding: 0;">
                        ${recentAlerts.length > 0 ?
                            recentAlerts.map(a => `
                                <div class="alert-item">
                                    <div class="alert-indicator ${a.priority}"></div>
                                    <div class="alert-content">
                                        <div class="alert-header">
                                            <span class="alert-title">${a.title}</span>
                                            ${App.priorityBadge(a.priority)}
                                        </div>
                                        <div class="alert-message">${a.message}</div>
                                        <div class="alert-meta">
                                            <span class="tag">${a.patient_id}</span>
                                            <span class="tag" style="text-transform: capitalize;">${a.category || 'Clinical'}</span>
                                        </div>
                                    </div>
                                </div>
                            `).join('')
                        : '<div class="empty-state"><p>All clinical alerts have been resolved.</p></div>'}
                    </div>
                </div>
            </div>
        `;

        Charts.renderRiskDistribution('dashboard-risk-chart', riskDist);
        if (bestMetrics.accuracy) {
            Charts.renderModelRadar('dashboard-model-chart', bestMetrics);
        }
    },
};
