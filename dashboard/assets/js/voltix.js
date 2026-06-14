/* ============================================
   ⚡ VOLTIX AI — JavaScript Engine
   Dynamic Data | Canvas Charts | Animations
   ============================================ */

class VoltixApp {
    constructor() {
        this.data = null;
        this.history = [];
        this.maxHistory = 100;
        this.updateInterval = 3000;
        this.currentSection = 'overview';
        this.isLoading = true;
        this.charts = {};
        this.toastQueue = [];

        this.init();
    }

    init() {
        this.setupLoader();
        this.setupNavigation();
        this.setupSearch();
        this.setupTheme();
        this.setupMobileMenu();
        this.setupCharts();
        this.startDataPolling();

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.key === 'r' && e.ctrlKey) {
                e.preventDefault();
                this.forceRefresh();
            }
        });
    }

    /* ─── Loader ──────────────────────────────── */
    setupLoader() {
        setTimeout(() => {
            document.getElementById('loader').classList.add('hidden');
            this.isLoading = false;
            this.showToast('⚡ Voltix AI Ready', 'Dashboard initialized successfully', 'success');
        }, 2000);
    }

    /* ─── Navigation ──────────────────────────── */
    setupNavigation() {
        const navItems = document.querySelectorAll('.nav-item');
        const sections = document.querySelectorAll('.section');

        navItems.forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const target = item.dataset.section;

                // Update nav
                navItems.forEach(n => n.classList.remove('active'));
                item.classList.add('active');

                // Update sections
                sections.forEach(s => s.classList.remove('active'));
                document.getElementById(target).classList.add('active');

                this.currentSection = target;
                this.updatePageTitle(target);

                // Refresh charts if needed
                if (target === 'analytics') this.updateAnalyticsCharts();
                if (target === 'monitor') this.updateMonitorChart();
            });
        });
    }

    updatePageTitle(section) {
        const titles = {
            'overview': ['Home Overview', 'Real-time energy intelligence'],
            'monitor': ['Live Monitor', 'Real-time power & metrics tracking'],
            'appliances': ['Smart Appliances', 'Per-device consumption analysis'],
            'analytics': ['Energy Analytics', 'Historical usage & trends'],
            'ai-insights': ['AI Insights', 'Machine learning recommendations'],
            'billing': ['Bill Prediction', 'AI-powered cost forecasting']
        };
        const [title, sub] = titles[section] || ['Voltix AI', ''];
        document.getElementById('page-title').textContent = title;
        document.getElementById('page-subtitle').textContent = sub;
    }

    /* ─── Search ──────────────────────────────── */
    setupSearch() {
        const searchInput = document.getElementById('search-input');
        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase();
            const cards = document.querySelectorAll('.appliance-card');
            cards.forEach(card => {
                const name = card.querySelector('.appliance-name')?.textContent.toLowerCase() || '';
                card.style.display = name.includes(query) ? '' : 'none';
            });
        });
    }

    /* ─── Theme Toggle ────────────────────────── */
    setupTheme() {
        const toggle = document.getElementById('theme-toggle');
        let isDark = true;
        toggle.addEventListener('click', () => {
            isDark = !isDark;
            document.body.style.filter = isDark ? '' : 'invert(1) hue-rotate(180deg)';
            toggle.querySelector('span').textContent = isDark ? '🌙' : '☀️';
        });
    }

    /* ─── Mobile Menu ─────────────────────────── */
    setupMobileMenu() {
        const toggle = document.getElementById('menu-toggle');
        const sidebar = document.getElementById('sidebar');
        toggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
    }

    /* ─── Data Polling ────────────────────────── */
    startDataPolling() {
        this.fetchData();
        setInterval(() => this.fetchData(), this.updateInterval);

        // Update connection status
        setInterval(() => {
            const status = document.getElementById('conn-status');
            const dot = status.querySelector('.conn-dot');
            dot.style.background = '#00d4aa';
            setTimeout(() => {
                dot.style.background = '#00d4aa';
            }, 500);
        }, this.updateInterval);
    }

    async fetchData() {
        try {
            const response = await fetch('data/energy_data.json?t=' + Date.now());
            if (!response.ok) throw new Error('Data unavailable');

            const newData = await response.json();
            this.data = newData;

            // Add to history
            this.history.push({
                time: Date.now(),
                power: newData.metrics.power,
                voltage: newData.metrics.voltage,
                current: newData.metrics.current
            });
            if (this.history.length > this.maxHistory) this.history.shift();

            this.updateDashboard();
            this.updateLastUpdateTime();

        } catch (err) {
            console.warn('Data fetch failed:', err);
            this.showToast('⚠️ Connection Issue', 'Using cached data', 'warning');
        }
    }

    forceRefresh() {
        const btn = document.getElementById('refresh-btn');
        btn.querySelector('.refresh-spin').classList.add('spinning');
        this.fetchData();
        setTimeout(() => {
            btn.querySelector('.refresh-spin').classList.remove('spinning');
        }, 500);
    }

    updateLastUpdateTime() {
        const now = new Date();
        document.getElementById('last-update').textContent = 
            'Updated: ' + now.toLocaleTimeString();
    }

    /* ─── Dashboard Updates ───────────────────── */
    updateDashboard() {
        if (!this.data) return;

        const m = this.data.metrics;
        const apps = this.data.appliances;

        // Hero Cards
        this.animateValue('current-power', m.power, 'W');
        this.animateValue('today-energy', m.daily_kwh.toFixed(2), ' kWh');
        this.animateValue('monthly-bill', '₹' + Math.round(this.data.billing.monthly_estimate));

        // Score
        const score = this.data.home_score;
        document.getElementById('home-score').textContent = score;
        document.getElementById('score-text').textContent = this.data.score_label;

        // Score ring animation
        const circle = document.getElementById('score-circle');
        const circumference = 2 * Math.PI * 42;
        const offset = circumference - (score / 100) * circumference;
        circle.style.strokeDashoffset = offset;

        // Color based on score
        const colors = {
            excellent: ['#00d4aa', '#00a8e8'],
            good: ['#00d4aa', '#f0c040'],
            fair: ['#f0c040', '#ffa502'],
            poor: ['#ff6348', '#ff4757']
        };
        const label = this.data.score_label.toLowerCase();
        const [c1, c2] = colors[label] || colors.good;
        const gradient = document.getElementById('scoreGradient');
        if (gradient) {
            gradient.innerHTML = `
                <stop offset="0%" stop-color="${c1}"/>
                <stop offset="100%" stop-color="${c2}"/>
            `;
        }

        // Quick Stats
        const activeCount = Object.values(apps).filter(a => a.status === 'ON').length;
        document.getElementById('active-apps').textContent = activeCount;
        document.getElementById('voltage-val').textContent = m.voltage + 'V';
        document.getElementById('current-val').textContent = m.current + 'A';
        document.getElementById('freq-val').textContent = m.frequency + 'Hz';
        document.getElementById('peak-val').textContent = this.data.system.peak_power + 'W';

        // Energy progress
        const progress = Math.min((m.daily_kwh / 8.0) * 100, 100);
        document.getElementById('energy-progress').style.width = progress + '%';

        // Bill comparison
        const prevBill = this.data.billing.monthly_estimate * 0.92;
        const change = ((this.data.billing.monthly_estimate - prevBill) / prevBill * 100).toFixed(1);
        const changeEl = document.getElementById('bill-change');
        changeEl.textContent = (change > 0 ? '+' : '') + change + '%';
        changeEl.style.color = change > 0 ? '#ff4757' : '#00d4aa';

        // Sparkline
        this.updateSparkline();

        // Power trend
        this.updatePowerTrend();

        // Insights
        this.updateInsights();

        // Alerts
        this.processAlerts();

        // Appliances
        this.updateAppliances();

        // Charts (if visible)
        if (this.currentSection === 'monitor') this.updateMonitorChart();
        if (this.currentSection === 'analytics') this.updateAnalyticsCharts();
        if (this.currentSection === 'billing') this.updateBillingChart();
    }

    animateValue(id, value, suffix = '') {
        const el = document.getElementById(id);
        if (!el) return;

        const current = parseFloat(el.textContent.replace(/[^0-9.-]/g, '')) || 0;
        const target = parseFloat(value.toString().replace(/[^0-9.-]/g, '')) || 0;

        if (Math.abs(current - target) < 0.1) {
            el.textContent = value + suffix;
            return;
        }

        const duration = 800;
        const start = performance.now();

        const animate = (now) => {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            const currentVal = current + (target - current) * eased;

            if (suffix === 'W' || suffix === ' kWh') {
                el.textContent = Math.round(currentVal) + suffix;
            } else if (suffix === '') {
                el.textContent = '₹' + Math.round(currentVal);
            } else {
                el.textContent = currentVal.toFixed(2) + suffix;
            }

            if (progress < 1) requestAnimationFrame(animate);
        };

        requestAnimationFrame(animate);
    }

    updateSparkline() {
        if (this.history.length < 2) return;

        const recent = this.history.slice(-20);
        const max = Math.max(...recent.map(h => h.power), 1);
        const min = Math.min(...recent.map(h => h.power), 0);
        const range = max - min || 1;

        const points = recent.map((h, i) => {
            const x = (i / (recent.length - 1)) * 200;
            const y = 40 - ((h.power - min) / range) * 35;
            return `${x.toFixed(1)},${y.toFixed(1)}`;
        });

        const path = document.getElementById('sparkline-path');
        if (path) {
            path.setAttribute('d', `M${points.join(' L')}`);
        }
    }

    updatePowerTrend() {
        if (this.history.length < 3) return;

        const recent = this.history.slice(-3);
        const avg = recent.reduce((a, b) => a + b.power, 0) / 3;
        const prev = this.history.slice(-6, -3);
        const prevAvg = prev.length ? prev.reduce((a, b) => a + b.power, 0) / prev.length : avg;

        const diff = ((avg - prevAvg) / prevAvg * 100);
        const trendEl = document.getElementById('power-trend');

        let arrow, text, color;
        if (Math.abs(diff) < 5) {
            arrow = '→'; text = 'Stable'; color = '#94a3b8';
        } else if (diff > 0) {
            arrow = '↑'; text = `+${diff.toFixed(1)}%`; color = '#ff4757';
        } else {
            arrow = '↓'; text = `${diff.toFixed(1)}%`; color = '#00d4aa';
        }

        trendEl.innerHTML = `<span class="trend-arrow" style="color:${color}">${arrow}</span> <span class="trend-text" style="color:${color}">${text}</span>`;
    }

    updateInsights() {
        const list = document.getElementById('insights-list');
        if (!list || !this.data.insights) return;

        list.innerHTML = '';
        this.data.insights.forEach((insight, i) => {
            const type = insight.includes('🔺') || insight.includes('🚨') ? 'danger' :
                        insight.includes('⚡') || insight.includes('⚠️') ? 'warning' : 'info';

            const item = document.createElement('div');
            item.className = `insight-item ${type}`;
            item.style.animationDelay = `${i * 0.1}s`;
            item.innerHTML = `
                <span class="insight-icon">${insight.split(' ')[0]}</span>
                <span class="insight-text">${insight.substring(2)}</span>
                <span class="insight-time">${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
            `;
            list.appendChild(item);
        });

        // AI Insights page
        if (this.data.insights.length > 0) {
            document.getElementById('insight-1-title').textContent = this.data.insights[0]?.substring(2) || 'Analyzing...';
            document.getElementById('insight-1-desc').textContent = 'Based on current consumption patterns';
        }
        if (this.data.insights.length > 1) {
            document.getElementById('insight-2-title').textContent = this.data.insights[1]?.substring(2) || 'Analyzing...';
            document.getElementById('insight-2-desc').textContent = 'Comparing with historical baseline';
        }
        if (this.data.insights.length > 2) {
            document.getElementById('insight-3-title').textContent = this.data.insights[2]?.substring(2) || 'Analyzing...';
            document.getElementById('insight-3-desc').textContent = 'AI optimization recommendation';
        }

        // Savings
        const savingsList = document.getElementById('savings-list');
        if (savingsList) {
            savingsList.innerHTML = `
                <div class="saving-item">
                    <span class="saving-icon">🌡️</span>
                    <span class="saving-text">Set AC to 24°C instead of 18°C</span>
                    <span class="saving-amount">₹180/mo</span>
                </div>
                <div class="saving-item">
                    <span class="saving-icon">💡</span>
                    <span class="saving-text">Switch to LED bulbs in all rooms</span>
                    <span class="saving-amount">₹120/mo</span>
                </div>
                <div class="saving-item">
                    <span class="saving-icon">⏰</span>
                    <span class="saving-text">Run washing machine during off-peak</span>
                    <span class="saving-amount">₹95/mo</span>
                </div>
            `;
            document.getElementById('potential-savings').textContent = '₹395/mo';
        }
    }

    processAlerts() {
        if (!this.data.alerts || this.data.alerts.length === 0) return;

        this.data.alerts.forEach(alert => {
            const key = alert.title + alert.message;
            if (!this.shownAlerts) this.shownAlerts = new Set();

            if (!this.shownAlerts.has(key)) {
                this.shownAlerts.add(key);
                this.showToast(alert.icon + ' ' + alert.title, alert.message, alert.type);
            }
        });
    }

    showToast(title, message, type = 'info') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = 'toast';

        const icons = { success: '✅', warning: '⚠️', danger: '🔴', info: 'ℹ️' };
        const colors = { success: '#00d4aa', warning: '#ffa502', danger: '#ff4757', info: '#00a8e8' };

        toast.innerHTML = `
            <span class="toast-icon">${icons[type] || 'ℹ️'}</span>
            <div class="toast-content">
                <div class="toast-title" style="color: ${colors[type] || '#fff'}">${title}</div>
                <div class="toast-msg">${message}</div>
            </div>
            <button class="toast-close">×</button>
        `;

        toast.querySelector('.toast-close').addEventListener('click', () => {
            toast.classList.add('removing');
            setTimeout(() => toast.remove(), 300);
        });

        container.appendChild(toast);

        setTimeout(() => {
            if (toast.parentNode) {
                toast.classList.add('removing');
                setTimeout(() => toast.remove(), 300);
            }
        }, 5000);
    }

    /* ─── Appliance Cards ─────────────────────── */
    updateAppliances() {
        const grid = document.getElementById('appliance-grid');
        if (!grid || !this.data.appliances) return;

        const icons = {
            'AC': '❄️', 'Refrigerator': '🧊', 'Washing Machine': '🌀',
            'TV': '📺', 'Lights': '💡'
        };

        grid.innerHTML = '';

        Object.entries(this.data.appliances).forEach(([name, app], i) => {
            const card = document.createElement('div');
            card.className = `appliance-card ${app.status === 'ON' ? 'on' : 'off'} ${app.fault ? 'fault' : ''}`;
            card.style.animationDelay = `${i * 0.05}s`;
            card.style.animation = 'sectionFade 0.4s ease both';

            const healthClass = app.health > 90 ? 'excellent' : 
                               app.health > 75 ? 'good' : 
                               app.health > 50 ? 'fair' : 'poor';

            card.innerHTML = `
                <div class="appliance-header">
                    <div class="appliance-icon">${icons[name] || '🔌'}</div>
                    <span class="appliance-status ${app.status === 'ON' ? 'on' : 'off'} ${app.fault ? 'fault' : ''}">
                        ${app.fault ? 'FAULT' : app.status}
                    </span>
                </div>
                <div class="appliance-name">${name}</div>
                <div class="appliance-rating">Energy Rating: ${app.rating}</div>
                <div class="appliance-stats">
                    <div class="appliance-stat">
                        <div class="appliance-stat-label">Power</div>
                        <div class="appliance-stat-value">${app.power}W</div>
                    </div>
                    <div class="appliance-stat">
                        <div class="appliance-stat-label">Today</div>
                        <div class="appliance-stat-value">${app.daily_wh}Wh</div>
                    </div>
                    <div class="appliance-stat">
                        <div class="appliance-stat-label">Current</div>
                        <div class="appliance-stat-value">${app.current}A</div>
                    </div>
                    <div class="appliance-stat">
                        <div class="appliance-stat-label">Status</div>
                        <div class="appliance-stat-value">${app.efficiency}</div>
                    </div>
                </div>
                <div class="appliance-health">
                    <div class="health-bar">
                        <div class="health-fill ${healthClass}" style="width: ${app.health}%"></div>
                    </div>
                    <span class="health-text">${Math.round(app.health)}%</span>
                </div>
            `;

            grid.appendChild(card);
        });
    }

    /* ─── Canvas Charts ───────────────────────── */
    setupCharts() {
        this.setupRealtimeChart();
        this.setupBarChart();
        this.setupPieChart();
        this.setupCostChart();
    }

    setupRealtimeChart() {
        const canvas = document.getElementById('powerCanvas');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.parentElement.getBoundingClientRect();

        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);

        this.charts.realtime = { canvas, ctx, width: rect.width, height: rect.height };
    }

    updateMonitorChart() {
        const chart = this.charts.realtime;
        if (!chart || !this.history.length) return;

        const { ctx, width, height } = chart;
        const data = this.history.slice(-60);

        ctx.clearRect(0, 0, width, height);

        // Grid
        ctx.strokeStyle = 'rgba(255,255,255,0.03)';
        ctx.lineWidth = 1;
        for (let i = 0; i < 5; i++) {
            const y = (height / 5) * i;
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.stroke();
        }

        // Threshold line
        const thresholdY = height * 0.3;
        ctx.strokeStyle = 'rgba(255, 71, 87, 0.3)';
        ctx.setLineDash([5, 5]);
        ctx.beginPath();
        ctx.moveTo(0, thresholdY);
        ctx.lineTo(width, thresholdY);
        ctx.stroke();
        ctx.setLineDash([]);

        // Power line
        const max = Math.max(...data.map(d => d.power), 100);
        const min = Math.min(...data.map(d => d.power), 0);
        const range = max - min || 1;

        const points = data.map((d, i) => ({
            x: (i / (data.length - 1)) * width,
            y: height - ((d.power - min) / range) * (height - 40) - 20
        }));

        // Gradient fill
        const gradient = ctx.createLinearGradient(0, 0, 0, height);
        gradient.addColorStop(0, 'rgba(0, 212, 170, 0.2)');
        gradient.addColorStop(1, 'rgba(0, 212, 170, 0)');

        ctx.beginPath();
        ctx.moveTo(points[0].x, height);
        points.forEach(p => ctx.lineTo(p.x, p.y));
        ctx.lineTo(points[points.length - 1].x, height);
        ctx.closePath();
        ctx.fillStyle = gradient;
        ctx.fill();

        // Line
        ctx.beginPath();
        ctx.moveTo(points[0].x, points[0].y);
        points.forEach(p => ctx.lineTo(p.x, p.y));
        ctx.strokeStyle = '#00d4aa';
        ctx.lineWidth = 2;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.stroke();

        // Glow
        ctx.beginPath();
        ctx.moveTo(points[0].x, points[0].y);
        points.forEach(p => ctx.lineTo(p.x, p.y));
        ctx.strokeStyle = 'rgba(0, 212, 170, 0.3)';
        ctx.lineWidth = 6;
        ctx.stroke();

        // Current point
        const last = points[points.length - 1];
        ctx.beginPath();
        ctx.arc(last.x, last.y, 4, 0, Math.PI * 2);
        ctx.fillStyle = '#00d4aa';
        ctx.fill();
        ctx.beginPath();
        ctx.arc(last.x, last.y, 8, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(0, 212, 170, 0.3)';
        ctx.fill();
    }

    setupBarChart() {
        const canvas = document.getElementById('barCanvas');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.parentElement.getBoundingClientRect();

        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);

        this.charts.bar = { canvas, ctx, width: rect.width, height: rect.height };

        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                this.updateAnalyticsCharts();
            });
        });
    }

    updateAnalyticsCharts() {
        if (!this.data || !this.data.history) return;

        const activeTab = document.querySelector('.tab-btn.active')?.dataset.chart || 'hourly';
        const chart = this.charts.bar;
        if (!chart) return;

        const { ctx, width, height } = chart;
        const data = activeTab === 'hourly' ? this.data.history.hourly :
                    activeTab === 'daily' ? this.data.history.daily :
                    this.data.history.daily;

        ctx.clearRect(0, 0, width, height);

        const max = Math.max(...data.map(d => d.power || d.energy_kwh || 0), 1);
        const barWidth = (width / data.length) * 0.6;
        const gap = (width / data.length) * 0.4;

        data.forEach((d, i) => {
            const val = d.power || d.energy_kwh || 0;
            const barHeight = (val / max) * (height - 40);
            const x = i * (barWidth + gap) + gap / 2;
            const y = height - barHeight - 20;

            // Bar gradient
            const gradient = ctx.createLinearGradient(0, y, 0, height - 20);
            gradient.addColorStop(0, '#00d4aa');
            gradient.addColorStop(1, 'rgba(0, 212, 170, 0.2)');

            ctx.fillStyle = gradient;
            ctx.beginPath();
            ctx.roundRect(x, y, barWidth, barHeight, 4);
            ctx.fill();

            // Label
            ctx.fillStyle = '#64748b';
            ctx.font = '10px Inter';
            ctx.textAlign = 'center';
            ctx.fillText(d.hour || d.day, x + barWidth / 2, height - 5);
        });

        // Update pie chart
        this.updatePieChart();
    }

    setupPieChart() {
        const canvas = document.getElementById('pieCanvas');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.parentElement.getBoundingClientRect();

        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);

        this.charts.pie = { canvas, ctx, width: rect.width, height: rect.height };
    }

    updatePieChart() {
        const chart = this.charts.pie;
        if (!chart || !this.data?.appliances) return;

        const { ctx, width, height } = chart;
        const apps = this.data.appliances;

        const colors = ['#00d4aa', '#00a8e8', '#f0c040', '#ff6b6b', '#a29bfe'];
        const total = Object.values(apps).reduce((a, b) => a + b.power, 0) || 1;

        const centerX = width / 2;
        const centerY = height / 2;
        const radius = Math.min(width, height) / 2 - 20;

        let currentAngle = -Math.PI / 2;

        const legendData = [];

        Object.entries(apps).forEach(([name, app], i) => {
            const sliceAngle = (app.power / total) * Math.PI * 2;
            const endAngle = currentAngle + sliceAngle;

            // Slice
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.arc(centerX, centerY, radius, currentAngle, endAngle);
            ctx.closePath();
            ctx.fillStyle = colors[i % colors.length];
            ctx.fill();

            // Glow
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.arc(centerX, centerY, radius, currentAngle, endAngle);
            ctx.closePath();
            ctx.fillStyle = colors[i % colors.length] + '40';
            ctx.fill();

            currentAngle = endAngle;

            legendData.push({ name, color: colors[i % colors.length], pct: ((app.power / total) * 100).toFixed(1) });
        });

        // Center hole
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius * 0.5, 0, Math.PI * 2);
        ctx.fillStyle = '#111827';
        ctx.fill();

        // Center text
        ctx.fillStyle = '#fff';
        ctx.font = 'bold 14px Inter';
        ctx.textAlign = 'center';
        ctx.fillText(total.toFixed(0) + 'W', centerX, centerY - 5);
        ctx.fillStyle = '#64748b';
        ctx.font = '11px Inter';
        ctx.fillText('Total', centerX, centerY + 12);

        // Legend
        const legend = document.getElementById('pie-legend');
        if (legend) {
            legend.innerHTML = legendData.map(d => `
                <div class="pie-legend-item">
                    <span class="pie-legend-dot" style="background: ${d.color}"></span>
                    <span>${d.name} (${d.pct}%)</span>
                </div>
            `).join('');
        }
    }

    setupCostChart() {
        const canvas = document.getElementById('costCanvas');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        const rect = canvas.parentElement.getBoundingClientRect();

        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);

        this.charts.cost = { canvas, ctx, width: rect.width, height: rect.height };
    }

    updateBillingChart() {
        const chart = this.charts.cost;
        if (!chart || !this.data?.history?.daily) return;

        const { ctx, width, height } = chart;
        const data = this.data.history.daily;

        ctx.clearRect(0, 0, width, height);

        const max = Math.max(...data.map(d => d.cost), 1);
        const points = data.map((d, i) => ({
            x: (i / (data.length - 1)) * (width - 40) + 20,
            y: height - 30 - ((d.cost / max) * (height - 50))
        }));

        // Area
        const gradient = ctx.createLinearGradient(0, 0, 0, height);
        gradient.addColorStop(0, 'rgba(0, 168, 232, 0.3)');
        gradient.addColorStop(1, 'rgba(0, 168, 232, 0)');

        ctx.beginPath();
        ctx.moveTo(points[0].x, height - 30);
        points.forEach(p => ctx.lineTo(p.x, p.y));
        ctx.lineTo(points[points.length - 1].x, height - 30);
        ctx.closePath();
        ctx.fillStyle = gradient;
        ctx.fill();

        // Line
        ctx.beginPath();
        ctx.moveTo(points[0].x, points[0].y);
        points.forEach(p => ctx.lineTo(p.x, p.y));
        ctx.strokeStyle = '#00a8e8';
        ctx.lineWidth = 2;
        ctx.stroke();

        // Points
        points.forEach(p => {
            ctx.beginPath();
            ctx.arc(p.x, p.y, 3, 0, Math.PI * 2);
            ctx.fillStyle = '#00a8e8';
            ctx.fill();
        });

        // Labels
        ctx.fillStyle = '#64748b';
        ctx.font = '10px Inter';
        ctx.textAlign = 'center';
        data.forEach((d, i) => {
            const x = points[i].x;
            ctx.fillText(d.day, x, height - 10);
        });

        // Update billing values
        document.getElementById('bill-amount').textContent = '₹' + Math.round(this.data.billing.monthly_estimate);
        document.getElementById('daily-cost').textContent = '₹' + this.data.billing.daily_cost;
        document.getElementById('projected-kwh').textContent = this.data.billing.projected_kwh + ' kWh';

        const trend = ((this.data.billing.monthly_estimate - 1500) / 1500 * 100).toFixed(1);
        document.getElementById('bill-trend').textContent = 
            (trend > 0 ? '↑' : '↓') + ' ' + Math.abs(trend) + '% vs typical household';
    }

    /* ─── Gauge Updates ───────────────────────── */
    updateGauges() {
        if (!this.data) return;

        const m = this.data.metrics;
        const circumference = 2 * Math.PI * 50;

        // Voltage gauge (180-260V range)
        const voltPct = Math.max(0, Math.min(1, (m.voltage - 180) / 80));
        const voltOffset = circumference - (voltPct * circumference * 0.75);
        document.getElementById('volt-arc').style.strokeDashoffset = voltOffset;
        document.getElementById('volt-text').textContent = m.voltage;

        // Current gauge (0-20A range)
        const ampPct = Math.max(0, Math.min(1, m.current / 20));
        const ampOffset = circumference - (ampPct * circumference * 0.75);
        document.getElementById('amp-arc').style.strokeDashoffset = ampOffset;
        document.getElementById('amp-text').textContent = m.current;
    }
}

// ─── Initialize ──────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    window.voltix = new VoltixApp();
});
