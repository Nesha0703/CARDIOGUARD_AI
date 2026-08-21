/**
 * CardioGuard AI — Clinical Decision Support Alerts
 */

const AlertsPage = {
    currentPriority: 'all',
    currentCategory: 'all',

    async render() {
        const page = document.getElementById('page-alerts');
        page.innerHTML = '<div class="skeleton skeleton-card" style="height:480px"></div>';

        try {
            const data = await App.api('/alerts/');
            const alerts = data.alerts || [];
            App.alertsData = alerts;

            const total = alerts.length;
            const critical = alerts.filter(a => a.priority === 'critical').length;
            const warning = alerts.filter(a => a.priority === 'warning').length;
            const info = alerts.filter(a => a.priority === 'info').length;
            const unack = alerts.filter(a => !a.acknowledged).length;

            const categories = [...new Set(alerts.map(a => a.category || 'Clinical'))];

            page.innerHTML = `
                <!-- Alert Statistics -->
                <div class="kpi-grid" style="grid-template-columns: repeat(5, 1fr); margin-bottom: 24px;">
                    <div class="kpi-card cyan">
                        <div class="kpi-value">${total}</div>
                        <div class="kpi-label">Total Generated Alerts</div>
                    </div>
                    <div class="kpi-card crimson">
                        <div class="kpi-value">${critical}</div>
                        <div class="kpi-label">Critical Alerts</div>
                    </div>
                    <div class="kpi-card amber">
                        <div class="kpi-value">${warning}</div>
                        <div class="kpi-label">Warning Priority</div>
                    </div>
                    <div class="kpi-card cyan">
                        <div class="kpi-value">${info}</div>
                        <div class="kpi-label">Informational</div>
                    </div>
                    <div class="kpi-card emerald">
                        <div class="kpi-value">${unack}</div>
                        <div class="kpi-label">Action Pending</div>
                    </div>
                </div>

                <!-- Filters -->
                <div class="filter-bar">
                    <span style="font-size: 0.78rem; color: var(--text-tertiary); font-weight: 600; text-transform: uppercase;">Severity:</span>
                    <button class="filter-chip active" data-priority="all">All (${total})</button>
                    <button class="filter-chip" data-priority="critical">Critical (${critical})</button>
                    <button class="filter-chip" data-priority="warning">Warning (${warning})</button>
                    <button class="filter-chip" data-priority="info">Informational (${info})</button>

                    <span style="font-size: 0.78rem; color: var(--text-tertiary); font-weight: 600; text-transform: uppercase; margin-left: 16px;">Category:</span>
                    <button class="filter-chip active" data-category="all">All</button>
                    ${categories.map(c => `<button class="filter-chip" data-category="${c}" style="text-transform: capitalize;">${c}</button>`).join('')}
                </div>

                <!-- Alert Feed -->
                <div class="card">
                    <div class="card-body" style="padding: 0;">
                        <div id="alerts-list">
                            ${this.renderAlertList(alerts)}
                        </div>
                    </div>
                </div>
            `;

            document.querySelectorAll('[data-priority]').forEach(chip => {
                chip.addEventListener('click', () => {
                    document.querySelectorAll('[data-priority]').forEach(c => c.classList.remove('active'));
                    chip.classList.add('active');
                    this.currentPriority = chip.dataset.priority;
                    this.applyFilters();
                });
            });

            document.querySelectorAll('[data-category]').forEach(chip => {
                chip.addEventListener('click', () => {
                    document.querySelectorAll('[data-category]').forEach(c => c.classList.remove('active'));
                    chip.classList.add('active');
                    this.currentCategory = chip.dataset.category;
                    this.applyFilters();
                });
            });

        } catch (e) {
            page.innerHTML = `<div class="empty-state"><p>Unable to retrieve clinical alerts.</p></div>`;
        }
    },

    renderAlertList(alerts) {
        if (alerts.length === 0) {
            return '<div class="empty-state"><p>No clinical alerts match the selected criteria.</p></div>';
        }

        return alerts.map(a => `
            <div class="alert-item ${a.acknowledged ? 'acknowledged' : ''}" id="alert-${a.id}">
                <div class="alert-indicator ${a.priority}"></div>
                <div class="alert-content">
                    <div class="alert-header">
                        <span class="alert-title">${a.title}</span>
                        <div style="display: flex; gap: 8px; align-items: center;">
                            ${App.priorityBadge(a.priority)}
                            <span class="tag" style="text-transform: capitalize;">${a.category || 'Clinical'}</span>
                        </div>
                    </div>
                    <div class="alert-message">${a.message}</div>
                    <div class="alert-action">
                        <span class="action-label">Clinical Directive:</span> ${a.recommended_action}
                    </div>
                    <div class="alert-meta">
                        <span class="tag" style="color: var(--brand-cyan); font-weight: 600;">${a.patient_id}</span>
                        ${!a.acknowledged ? `<button class="btn btn-success btn-sm" onclick="AlertsPage.acknowledge('${a.id}')">Acknowledge & Sign</button>` : '<span class="tag" style="color: #34d399; background: rgba(16, 185, 129, 0.1); border-color: rgba(16, 185, 129, 0.25);">Acknowledged</span>'}
                    </div>
                </div>
            </div>
        `).join('');
    },

    applyFilters() {
        let filtered = App.alertsData || [];

        if (this.currentPriority !== 'all') {
            filtered = filtered.filter(a => a.priority === this.currentPriority);
        }

        if (this.currentCategory !== 'all') {
            filtered = filtered.filter(a => (a.category || 'Clinical') === this.currentCategory);
        }

        const list = document.getElementById('alerts-list');
        if (list) list.innerHTML = this.renderAlertList(filtered);
    },

    async acknowledge(alertId) {
        try {
            await App.api(`/alerts/${alertId}/acknowledge`, { method: 'PUT' });

            const alert = (App.alertsData || []).find(a => a.id === alertId);
            if (alert) alert.acknowledged = true;

            this.applyFilters();
            App.updateAlertBadge();
        } catch (e) {
            console.error('Failed to acknowledge alert', e);
        }
    },
};
