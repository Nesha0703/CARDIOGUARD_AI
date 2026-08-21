/**
 * CardioGuard AI — Clinical Chart Visualizations
 * Precision Chart.js configurations styled to match the cyber-cyan hospital palette.
 */

const Charts = {
    instances: {},

    destroy(canvasId) {
        if (this.instances[canvasId]) {
            this.instances[canvasId].destroy();
            delete this.instances[canvasId];
        }
    },

    /**
     * Risk Distribution Donut Chart
     */
    renderRiskDistribution(canvasId, distribution) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const labels = ['Low Risk', 'Moderate Risk', 'High Risk', 'Critical Risk'];
        const data = [
            distribution['Low'] || 0,
            distribution['Moderate'] || 0,
            distribution['High'] || 0,
            distribution['Critical'] || 0,
        ];
        const colors = ['#10b981', '#f59e0b', '#f43f5e', '#e11d48'];
        const borderColors = ['rgba(16,185,129,0.3)', 'rgba(245,158,11,0.3)', 'rgba(244,63,94,0.3)', 'rgba(225,29,72,0.4)'];

        this.instances[canvasId] = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels,
                datasets: [{
                    data,
                    backgroundColor: colors,
                    borderColor: borderColors,
                    borderWidth: 2,
                    hoverOffset: 6,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '74%',
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#94a3b8',
                            font: { family: "'Inter', sans-serif", size: 11, weight: 500 },
                            padding: 14,
                            usePointStyle: true,
                            pointStyleWidth: 8,
                        },
                    },
                    tooltip: {
                        backgroundColor: '#0a152d',
                        titleColor: '#00f0ff',
                        bodyColor: '#f8fafc',
                        borderColor: 'rgba(0, 240, 255, 0.3)',
                        borderWidth: 1,
                        cornerRadius: 8,
                        padding: 12,
                    },
                },
            },
        });
    },

    /**
     * Longitudinal Vitals Line Chart
     */
    renderVitalsChart(canvasId, visits) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const labels = visits.map(v => {
            const d = new Date(v.date);
            return d.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
        });

        this.instances[canvasId] = new Chart(ctx, {
            type: 'line',
            data: {
                labels,
                datasets: [
                    {
                        label: 'Systolic BP (mmHg)',
                        data: visits.map(v => v.systolic_bp),
                        borderColor: '#00f0ff',
                        backgroundColor: 'rgba(0, 240, 255, 0.08)',
                        fill: true,
                        tension: 0.35,
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        pointBackgroundColor: '#00f0ff',
                        borderWidth: 2,
                    },
                    {
                        label: 'Heart Rate (bpm)',
                        data: visits.map(v => v.heart_rate),
                        borderColor: '#38bdf8',
                        backgroundColor: 'rgba(56, 189, 248, 0.05)',
                        fill: false,
                        tension: 0.35,
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        pointBackgroundColor: '#38bdf8',
                        borderWidth: 2,
                    },
                    {
                        label: 'Serum Cholesterol (mg/dL)',
                        data: visits.map(v => v.cholesterol),
                        borderColor: '#f59e0b',
                        backgroundColor: 'transparent',
                        fill: false,
                        tension: 0.35,
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        pointBackgroundColor: '#f59e0b',
                        borderWidth: 2,
                        yAxisID: 'y1',
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: {
                        labels: {
                            color: '#94a3b8',
                            font: { family: "'Inter', sans-serif", size: 11 },
                            usePointStyle: true,
                            pointStyleWidth: 8,
                        },
                    },
                    tooltip: {
                        backgroundColor: '#0a152d',
                        titleColor: '#00f0ff',
                        bodyColor: '#f8fafc',
                        borderColor: 'rgba(0, 240, 255, 0.3)',
                        borderWidth: 1,
                        cornerRadius: 8,
                        padding: 10,
                    },
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(56, 189, 248, 0.06)' },
                        ticks: { color: '#64748b', font: { size: 10 } },
                    },
                    y: {
                        grid: { color: 'rgba(56, 189, 248, 0.06)' },
                        ticks: { color: '#94a3b8', font: { size: 10 } },
                        title: { display: true, text: 'BP (mmHg) / HR (bpm)', color: '#64748b', font: { size: 10 } },
                    },
                    y1: {
                        position: 'right',
                        grid: { drawOnChartArea: false },
                        ticks: { color: '#f59e0b', font: { size: 10 } },
                        title: { display: true, text: 'Cholesterol (mg/dL)', color: '#f59e0b', font: { size: 10 } },
                    },
                },
            },
        });
    },

    /**
     * Model Performance Radar Chart
     */
    renderModelRadar(canvasId, metrics) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const labels = ['Accuracy', 'Precision', 'Sensitivity', 'F1-Score', 'ROC AUC'];

        this.instances[canvasId] = new Chart(ctx, {
            type: 'radar',
            data: {
                labels,
                datasets: [{
                    label: 'Classifier Metrics',
                    data: [
                        metrics.accuracy * 100,
                        metrics.precision * 100,
                        metrics.recall * 100,
                        metrics.f1_score * 100,
                        metrics.roc_auc * 100,
                    ],
                    borderColor: '#00f0ff',
                    backgroundColor: 'rgba(0, 240, 255, 0.18)',
                    borderWidth: 2,
                    pointBackgroundColor: '#00f0ff',
                    pointBorderColor: '#050b18',
                    pointBorderWidth: 2,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#0a152d',
                        titleColor: '#00f0ff',
                        bodyColor: '#f8fafc',
                        borderColor: 'rgba(0, 240, 255, 0.3)',
                        borderWidth: 1,
                        cornerRadius: 8,
                        callbacks: {
                            label: (ctx) => `${ctx.label}: ${ctx.raw.toFixed(1)}%`,
                        },
                    },
                },
                scales: {
                    r: {
                        min: 60,
                        max: 100,
                        ticks: {
                            stepSize: 10,
                            color: '#64748b',
                            backdropColor: 'transparent',
                            font: { size: 9 },
                        },
                        grid: { color: 'rgba(56, 189, 248, 0.1)' },
                        angleLines: { color: 'rgba(56, 189, 248, 0.1)' },
                        pointLabels: {
                            color: '#cbd5e1',
                            font: { size: 11, family: "'Plus Jakarta Sans', sans-serif", weight: 600 },
                        },
                    },
                },
            },
        });
    },

    /**
     * Cross Model Comparison Chart
     */
    renderModelComparison(canvasId, modelMetrics) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const models = Object.keys(modelMetrics);
        const labels = models.map(n => n.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()));

        this.instances[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets: [
                    {
                        label: 'Accuracy',
                        data: models.map(m => (modelMetrics[m].accuracy * 100)),
                        backgroundColor: 'rgba(0, 240, 255, 0.75)',
                        borderColor: '#00f0ff',
                        borderWidth: 1,
                        borderRadius: 4,
                    },
                    {
                        label: 'F1-Score',
                        data: models.map(m => (modelMetrics[m].f1_score * 100)),
                        backgroundColor: 'rgba(16, 185, 129, 0.75)',
                        borderColor: '#10b981',
                        borderWidth: 1,
                        borderRadius: 4,
                    },
                    {
                        label: 'ROC AUC',
                        data: models.map(m => (modelMetrics[m].roc_auc * 100)),
                        backgroundColor: 'rgba(56, 189, 248, 0.75)',
                        borderColor: '#38bdf8',
                        borderWidth: 1,
                        borderRadius: 4,
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#94a3b8',
                            font: { family: "'Inter', sans-serif", size: 11 },
                            usePointStyle: true,
                        },
                    },
                    tooltip: {
                        backgroundColor: '#0a152d',
                        titleColor: '#00f0ff',
                        bodyColor: '#f8fafc',
                        borderColor: 'rgba(0, 240, 255, 0.3)',
                        borderWidth: 1,
                        cornerRadius: 8,
                        callbacks: { label: (ctx) => `${ctx.dataset.label}: ${ctx.raw.toFixed(1)}%` },
                    },
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: '#94a3b8', font: { size: 10 } },
                    },
                    y: {
                        min: 65,
                        max: 100,
                        grid: { color: 'rgba(56, 189, 248, 0.08)' },
                        ticks: {
                            color: '#64748b',
                            font: { size: 10 },
                            callback: v => v + '%',
                        },
                    },
                },
            },
        });
    },

    /**
     * Feature Importance Horizontal Bar Chart
     */
    renderFeatureImportance(canvasId, importance) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        const entries = Object.entries(importance).slice(0, 8);
        const labels = entries.map(([k]) => k);
        const data = entries.map(([, v]) => (v * 100));

        this.instances[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets: [{
                    data,
                    backgroundColor: [
                        'rgba(0, 240, 255, 0.8)',
                        'rgba(56, 189, 248, 0.8)',
                        'rgba(14, 165, 233, 0.8)',
                        'rgba(37, 99, 235, 0.8)',
                        'rgba(16, 185, 129, 0.8)',
                        'rgba(245, 158, 11, 0.8)',
                        'rgba(244, 63, 94, 0.8)',
                        'rgba(139, 92, 246, 0.8)'
                    ],
                    borderRadius: 4,
                }],
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#0a152d',
                        titleColor: '#00f0ff',
                        bodyColor: '#f8fafc',
                        borderColor: 'rgba(0, 240, 255, 0.3)',
                        borderWidth: 1,
                        cornerRadius: 8,
                        callbacks: { label: (ctx) => `Weight: ${ctx.raw.toFixed(1)}%` },
                    },
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(56, 189, 248, 0.08)' },
                        ticks: { color: '#64748b', font: { size: 10 }, callback: v => v + '%' },
                    },
                    y: {
                        grid: { display: false },
                        ticks: { color: '#cbd5e1', font: { size: 11, weight: 500 } },
                    },
                },
            },
        });
    },
};
