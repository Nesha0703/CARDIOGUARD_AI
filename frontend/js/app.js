/**
 * CardioGuard AI — Main Application Controller
 * Handles authentication, routing, API communication, and state management.
 */

const App = {
    API_BASE: '/api',
    currentPage: 'dashboard',
    dashboardData: null,
    patientsData: null,
    alertsData: null,
    currentUser: null,

    /**
     * Initialize application
     */
    async init() {
        this.setupAuth();
        this.setupNavigation();
        this.setupSearch();
        this.setupModal();

        // Check authentication state
        const savedAuth = localStorage.getItem('cardioguard_auth') || sessionStorage.getItem('cardioguard_auth');
        if (savedAuth) {
            try {
                this.currentUser = JSON.parse(savedAuth);
                this.showDashboard();
            } catch (e) {
                this.showLogin();
            }
        } else {
            this.showLogin();
        }
    },

    /**
     * Setup Authentication System
     */
    setupAuth() {
        const loginForm = document.getElementById('login-form');
        const errorMsg = document.getElementById('auth-error-msg');
        const logoutBtn = document.getElementById('btn-logout');

        if (loginForm) {
            loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                errorMsg.style.display = 'none';

                const username = document.getElementById('login-username').value.trim();
                const password = document.getElementById('login-password').value.trim();

                try {
                    let authData;
                    try {
                        authData = await this.api('/auth/login', {
                            method: 'POST',
                            body: JSON.stringify({ username, password })
                        });
                    } catch (err) {
                        // Direct validation fallback for offline / immediate access
                        if (username === 'admin' && password === 'admin@123') {
                            authData = {
                                success: true,
                                user: {
                                    username: 'admin',
                                    name: 'Admin',
                                    role: 'System Administrator'
                                }
                            };
                        } else {
                            throw err;
                        }
                    }

                    if (authData && authData.success) {
                        this.currentUser = authData.user;
                        sessionStorage.setItem('cardioguard_auth', JSON.stringify(authData.user));
                        this.showDashboard();
                    } else {
                        errorMsg.style.display = 'block';
                    }
                } catch (err) {
                    errorMsg.style.display = 'block';
                }
            });
        }

        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                sessionStorage.removeItem('cardioguard_auth');
                localStorage.removeItem('cardioguard_auth');
                this.currentUser = null;
                this.showLogin();
            });
        }
    },

    showLogin() {
        document.getElementById('auth-view').style.display = 'flex';
        document.getElementById('app-view').style.display = 'none';
        const uInput = document.getElementById('login-username');
        const pInput = document.getElementById('login-password');
        if (uInput) uInput.value = '';
        if (pInput) pInput.value = '';
    },

    showDashboard() {
        document.getElementById('auth-view').style.display = 'none';
        document.getElementById('app-view').style.display = 'flex';

        const nameEl = document.getElementById('admin-display-name');
        if (nameEl) nameEl.textContent = 'Admin';

        // Load initial route
        const hash = window.location.hash.replace('#', '') || 'dashboard';
        this.navigateTo(hash);
        this.updateAlertBadge();
    },

    /**
     * API Communication Layer
     */
    async api(endpoint, options = {}) {
        try {
            const response = await fetch(`${this.API_BASE}${endpoint}`, {
                headers: { 'Content-Type': 'application/json' },
                ...options,
            });
            if (!response.ok) {
                throw new Error(`API Error: ${response.status} ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API call failed: ${endpoint}`, error);
            throw error;
        }
    },

    /**
     * Navigation
     */
    setupNavigation() {
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const page = item.dataset.page;
                if (page) this.navigateTo(page);
            });
        });

        window.addEventListener('hashchange', () => {
            const hash = window.location.hash.replace('#', '') || 'dashboard';
            this.navigateTo(hash);
        });
    },

    async navigateTo(page) {
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.toggle('active', item.dataset.page === page);
        });

        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        const pageEl = document.getElementById(`page-${page}`);
        if (pageEl) pageEl.classList.add('active');

        const titles = {
            dashboard: { title: 'Clinical Dashboard', subtitle: 'Cardiovascular Risk Overview & Predictive Intelligence' },
            patients: { title: 'Patient Registry', subtitle: 'Hospital Patient Cohort & Longitudinal Health Records' },
            predictions: { title: 'Risk Prediction Engine', subtitle: 'Supervised ML Risk Stratification & Clinical Features' },
            treatments: { title: 'Treatment Protocols', subtitle: 'Evidence-Based Recommendations & Guidelines' },
            alerts: { title: 'Clinical Decision Alerts', subtitle: 'Real-Time Anomaly Detection & Monitoring' },
            analytics: { title: 'Model Diagnostics', subtitle: 'Validation Metrics & Feature Importance Analysis' },
        };

        const t = titles[page] || { title: page, subtitle: '' };
        document.getElementById('page-title').innerHTML = `<h2>${t.title}</h2><span class="page-subtitle">${t.subtitle}</span>`;

        this.currentPage = page;
        window.location.hash = page;

        try {
            switch (page) {
                case 'dashboard': await DashboardPage.render(); break;
                case 'patients': await PatientsPage.render(); break;
                case 'predictions': await PredictionsPage.render(); break;
                case 'treatments': await TreatmentsPage.render(); break;
                case 'alerts': await AlertsPage.render(); break;
                case 'analytics': await this.renderAnalytics(); break;
            }
        } catch (error) {
            console.error(`Error loading page ${page}:`, error);
            if (pageEl) {
                pageEl.innerHTML = `
                    <div class="empty-state">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/>
                            <line x1="9" y1="9" x2="15" y2="15"/>
                        </svg>
                        <p>Unable to retrieve clinical data. Please ensure the backend server is operational.</p>
                        <button class="btn btn-primary" onclick="App.navigateTo('${page}')">Retry Request</button>
                    </div>`;
            }
        }
    },

    /**
     * Search Handler
     */
    setupSearch() {
        const searchInput = document.getElementById('global-search');
        let debounceTimer;

        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                clearTimeout(debounceTimer);
                debounceTimer = setTimeout(() => {
                    const query = e.target.value.trim();
                    if (query.length >= 2) {
                        this.navigateTo('patients');
                        setTimeout(() => PatientsPage.search(query), 100);
                    }
                }, 250);
            });
        }
    },

    /**
     * Modal Dialog
     */
    setupModal() {
        const overlay = document.getElementById('modal-overlay');
        const closeBtn = document.getElementById('modal-close');

        if (closeBtn) closeBtn.addEventListener('click', () => this.closeModal());
        if (overlay) {
            overlay.addEventListener('click', (e) => {
                if (e.target === overlay) this.closeModal();
            });
        }

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') this.closeModal();
        });
    },

    openModal(title, content) {
        document.getElementById('modal-title').textContent = title;
        document.getElementById('modal-body').innerHTML = content;
        document.getElementById('modal-overlay').classList.add('active');
    },

    closeModal() {
        document.getElementById('modal-overlay').classList.remove('active');
    },

    /**
     * Alert Counter
     */
    async updateAlertBadge() {
        try {
            const data = await this.api('/alerts/');
            const unacknowledged = data.alerts.filter(a => !a.acknowledged).length;
            const badge = document.getElementById('alert-badge');
            if (badge) badge.textContent = unacknowledged;
            this.alertsData = data.alerts;
        } catch (e) {
            console.log('Unable to sync alert count');
        }
    },

    /**
     * Model Diagnostics & Analytics Page
     */
    async renderAnalytics() {
        const page = document.getElementById('page-analytics');
        page.innerHTML = '<div class="skeleton skeleton-card" style="height:380px"></div>';

        try {
            const metrics = await this.api('/dashboard/model-performance');
            const modelMetrics = metrics.model_metrics || {};
            const deployedModel = metrics.deployed_model || 'catboost';

            let modelsHtml = '';
            for (const [name, m] of Object.entries(modelMetrics)) {
                const isDeployed = name === deployedModel;
                modelsHtml += `
                    <div class="treatment-card" style="${isDeployed ? 'border-color: var(--brand-cyan); box-shadow: 0 0 16px rgba(0, 240, 255, 0.15);' : ''}">
                        <div class="treatment-card-header">
                            <div>
                                <div class="treatment-name">${this.formatModelName(name)}</div>
                                ${isDeployed ? '<span class="tag" style="background: rgba(0, 240, 255, 0.12); color: var(--brand-cyan); border-color: rgba(0, 240, 255, 0.3); margin-top: 4px;">Primary Deployed Classifier</span>' : ''}
                            </div>
                            <div class="risk-badge ${m.accuracy >= 0.85 ? 'low' : 'moderate'}">
                                ${(m.accuracy * 100).toFixed(1)}% Accuracy
                            </div>
                        </div>
                        <div class="treatment-meta" style="margin-top: 14px;">
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">Precision</span>
                                <span class="treatment-meta-value">${(m.precision * 100).toFixed(1)}%</span>
                            </div>
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">Recall (Sensitivity)</span>
                                <span class="treatment-meta-value">${(m.recall * 100).toFixed(1)}%</span>
                            </div>
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">F1-Score</span>
                                <span class="treatment-meta-value">${(m.f1_score * 100).toFixed(1)}%</span>
                            </div>
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">ROC AUC</span>
                                <span class="treatment-meta-value">${(m.roc_auc * 100).toFixed(1)}%</span>
                            </div>
                            ${m.cv_accuracy_mean ? `
                            <div class="treatment-meta-item">
                                <span class="treatment-meta-label">5-Fold CV Accuracy</span>
                                <span class="treatment-meta-value">${(m.cv_accuracy_mean * 100).toFixed(1)}% (+/- ${(m.cv_accuracy_std * 100).toFixed(1)}%)</span>
                            </div>` : ''}
                        </div>
                    </div>`;
            }

            const featureImportance = metrics.feature_importance || {};
            let fiHtml = '';
            const fiEntries = Object.entries(featureImportance).slice(0, 10);
            const maxFi = fiEntries.length > 0 ? fiEntries[0][1] : 1;

            fiEntries.forEach(([name, value]) => {
                const pct = (value / maxFi) * 100;
                fiHtml += `
                    <div style="margin-bottom: 12px;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                            <span style="font-size: 0.82rem; color: var(--text-secondary);">${name}</span>
                            <span style="font-size: 0.78rem; color: var(--brand-sky); font-weight: 600;">${(value * 100).toFixed(1)}%</span>
                        </div>
                        <div class="confidence-bar" style="width: 100%; height: 7px;">
                            <div class="confidence-fill high" style="width: ${pct}%;"></div>
                        </div>
                    </div>`;
            });

            page.innerHTML = `
                <div class="kpi-grid" style="grid-template-columns: repeat(3, 1fr);">
                    <div class="kpi-card cyan">
                        <div class="kpi-icon cyan"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg></div>
                        <div class="kpi-value">${metrics.dataset_size || 291}</div>
                        <div class="kpi-label">Validated Clinical Records</div>
                        <div class="kpi-note cyan">UCI Heart Disease Benchmark</div>
                    </div>
                    <div class="kpi-card emerald">
                        <div class="kpi-icon emerald"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg></div>
                        <div class="kpi-value">${Object.keys(modelMetrics).length}</div>
                        <div class="kpi-label">Algorithms Evaluated</div>
                        <div class="kpi-note emerald">Ensemble Cross-Validation</div>
                    </div>
                    <div class="kpi-card cyan">
                        <div class="kpi-icon cyan"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg></div>
                        <div class="kpi-value">${(metrics.features || []).length || 13}</div>
                        <div class="kpi-label">Diagnostic Biomarkers</div>
                        <div class="kpi-note cyan">Standardized Clinical Schema</div>
                    </div>
                </div>

                <div class="grid-2 mb-xl">
                    <div class="card">
                        <div class="card-header"><h3>Cross-Model Validation Comparison</h3></div>
                        <div class="card-body">
                            <div class="chart-container" style="height: 290px;"><canvas id="model-comparison-chart"></canvas></div>
                        </div>
                    </div>
                    <div class="card">
                        <div class="card-header"><h3>Biomarker Importance Ranking</h3></div>
                        <div class="card-body">${fiHtml || '<p class="empty-state">No feature importance available</p>'}</div>
                    </div>
                </div>

                <div class="card mb-xl">
                    <div class="card-header"><h3>Individual Classifier Evaluations</h3></div>
                    <div class="card-body">${modelsHtml}</div>
                </div>
            `;

            if (Object.keys(modelMetrics).length > 0) {
                Charts.renderModelComparison('model-comparison-chart', modelMetrics);
            }
        } catch (e) {
            page.innerHTML = `<div class="empty-state"><p>Unable to retrieve model analytics.</p></div>`;
        }
    },

    formatModelName(name) {
        return name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    },

    riskBadge(category) {
        const cls = (category || 'unknown').toLowerCase();
        return `<span class="risk-badge ${cls}"><span class="risk-badge-dot"></span>${category || 'Pending'}</span>`;
    },

    formatDate(dateStr) {
        if (!dateStr) return '—';
        const d = new Date(dateStr);
        return d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric', year: 'numeric' });
    },

    priorityBadge(priority) {
        return `<span class="priority-badge ${priority}">${priority}</span>`;
    },
};

document.addEventListener('DOMContentLoaded', () => App.init());
