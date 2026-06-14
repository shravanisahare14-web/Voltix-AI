# ⚡ Voltix AI — Smart Home Energy Intelligence Platform

> **AI-Powered Home Energy Intelligence Platform**  
> *Help homeowners understand, optimize, and reduce electricity consumption through AI-driven insights.*

[![Wokwi](https://img.shields.io/badge/Simulated-Wokwi-blue)](https://wokwi.com)
[![Python](https://img.shields.io/badge/Python-3.8+-green)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 🎯 What is Voltix AI?

Voltix AI is an **industry-oriented IoT project** that simulates a complete smart home energy monitoring system using:

- **Wokwi ESP32** simulation with ACS712 current sensor
- **Python Simulation Engine** that generates realistic energy data
- **Premium HTML/CSS/JS Dashboard** with real-time updates, AI insights, and bill prediction
- **No MQTT, No WebSockets, No Flask** — pure JSON file polling every 3 seconds

### Problem It Solves
- **Electricity waste** from unnoticed standby power and inefficient appliances
- **Unexpected high bills** with no visibility into consumption patterns
- **Appliance faults** that go undetected until they fail completely
- **Peak hour penalties** from utility providers

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Wokwi ESP32   │     │  Python Engine   │     │  HTML Dashboard │
│  (Simulated HW) │────▶│  (Data Generator)│────▶│  (Premium UI)   │
│  ACS712 Sensor  │     │  data/energy_    │     │  File Polling   │
│  Relay, Buzzer  │     │  data.json       │     │  Every 3 sec    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

**Data Flow:**
1. Python sim generates realistic appliance behavior (AC, Fridge, TV, etc.)
2. Writes `data/energy_data.json` every 3 seconds
3. Dashboard polls JSON file via `fetch()` 
4. Updates UI with animated counters, charts, and AI insights

---

## 🚀 Quick Start

### Prerequisites
```bash
python3 --version  # >= 3.8
```

### 1. Clone & Setup
```bash
git clone https://github.com/yourusername/voltix-ai.git
cd voltix-ai
```

### 2. Start Simulation Engine
```bash
cd python_simulation
python3 simulator.py
```
This starts generating `data/energy_data.json` every 3 seconds.

### 3. Launch Dashboard
```bash
# Option A: Python HTTP server (recommended)
cd dashboard
python3 -m http.server 8080

# Option B: VS Code Live Server extension
# Just right-click index.html → "Open with Live Server"

# Option C: Node.js (if installed)
npx serve .
```

Open browser: **`http://localhost:8080`**

### 4. Wokwi Simulation (Optional)
1. Go to [wokwi.com](https://wokwi.com)
2. Create new project → ESP32
3. Upload `wokwi_simulation/diagram.json`
4. Upload `wokwi_simulation/voltix_esp32.ino`
5. Run simulation to see hardware behavior

---

## 📁 Project Structure

```
voltix-ai/
│
├── wokwi_simulation/
│   ├── diagram.json              # Wokwi circuit diagram
│   └── voltix_esp32.ino          # ESP32 simulation code
│
├── python_simulation/
│   └── simulator.py              # Data generation engine
│
├── dashboard/
│   ├── index.html                # Main dashboard
│   └── assets/
│       ├── css/
│       │   └── voltix.css        # Premium dark theme styles
│       └── js/
│           └── voltix.js         # Dynamic data engine
│
├── data/
│   └── energy_data.json          # Live data (auto-generated)
│
├── docs/
│   └── ARCHITECTURE.md           # Detailed architecture docs
│
└── README.md                     # This file
```

---

## ✨ Features

### 🏠 Home Overview
- **Current Power Usage** — Live wattage with animated sparkline
- **Today's Consumption** — kWh with progress bar toward daily target
- **Estimated Monthly Bill** — AI forecast with trend comparison
- **Home Energy Score** — Animated ring gauge (0-100)
- **Active Appliances Counter** — Real-time device tracking

### 📡 Live Monitor
- **Real-time Power Chart** — Canvas-based smooth line graph
- **Voltage & Current Gauges** — SVG arc animations
- **Threshold Visualization** — Danger zone highlighting

### 🔌 Smart Appliance Panel
- **5 Simulated Appliances**: AC, Refrigerator, Washing Machine, TV, Lights
- **Real-time Status**: ON/OFF with color-coded cards
- **Per-device Metrics**: Power, Current, Daily Wh, Efficiency
- **Health Monitoring**: Visual health bar with degradation tracking
- **Fault Detection**: Animated alerts for abnormal power draw

### 🤖 AI Insights
- **Smart Recommendations**: Usage comparisons, peak-hour warnings
- **Savings Calculator**: AI-generated monthly savings plan
- **Priority Classification**: High/Medium/Low priority insights
- **Appliance Dominance Analysis**: "AC uses 42% of current power"

### 📊 Energy Analytics
- **Hourly/Daily/Weekly Charts**: Interactive bar charts
- **Appliance Share Pie Chart**: Canvas donut with percentages
- **Cost Trend Line**: 7-day spending visualization

### 💰 Bill Prediction
- **Current Month Estimate**: AI-projected bill amount
- **Daily Cost Breakdown**: Per-day spending tracking
- **Projected kWh**: End-of-month consumption forecast
- **Tiered Pricing**: Simulated utility rate structure

### 🚨 Smart Alerts
- **High Power Usage**: Toast notifications when >3500W
- **Appliance Faults**: Blinking red cards for detected faults
- **Night Usage Alert**: Unusual consumption detection (12AM-5AM)
- **Visual Indicators**: LED simulation on dashboard

---

## 🎨 UI/UX Highlights

| Feature | Implementation |
|---------|---------------|
| **Dark Glassmorphism** | Backdrop-filter blur, subtle borders |
| **Micro-interactions** | Hover lifts, glow effects, smooth transitions |
| **Animated Counters** | requestAnimationFrame number transitions |
| **Canvas Charts** | Real-time line, bar, and pie charts |
| **Loading Screen** | Branded spinner with gradient text |
| **Toast Notifications** | Slide-in alerts with auto-dismiss |
| **Responsive Design** | Mobile sidebar, adaptive grids |
| **Keyboard Shortcuts** | Ctrl+R for force refresh |

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Hardware Sim** | Wokwi ESP32 + ACS712 |
| **Data Engine** | Python 3.8+ |
| **Frontend** | Vanilla HTML5, CSS3, ES6+ |
| **Charts** | HTML5 Canvas API |
| **Styling** | CSS Variables, Flexbox, Grid |
| **Data Transfer** | JSON File Polling (no server needed) |

---

## 📸 Screenshots Checklist

For GitHub portfolio, capture these:

- [ ] **Project folder structure** in VS Code
- [ ] **Wokwi circuit diagram** with components wired
- [ ] **Dashboard Overview** — Hero cards with live data
- [ ] **Live Monitor** — Real-time chart updating
- [ ] **Appliance Panel** — All 5 devices with status
- [ ] **AI Insights** — Smart recommendations displayed
- [ ] **Analytics Charts** — Bar chart + Pie chart
- [ ] **Bill Prediction** — Monthly estimate screen
- [ ] **Mobile View** — Responsive sidebar collapsed
- [ ] **Toast Alert** — High power usage notification
- [ ] **JSON Data** — `data/energy_data.json` content
- [ ] **GitHub Repository** — Clean README preview

---

## 🎓 Interview Preparation

### Q1: "Explain your project."
> "Voltix AI is an IoT-based smart home energy monitoring system. I simulated an ESP32 with current sensors on Wokwi, built a Python engine that generates realistic appliance data, and created a premium HTML dashboard with real-time Canvas charts and AI-powered insights. The system detects appliance faults, predicts monthly bills, and recommends energy savings — all without relying on MQTT or WebSockets, using pure JSON file polling."

### Q2: "Why no MQTT/WebSockets?"
> "For a student project/demo, MQTT adds infrastructure complexity (broker setup, credentials, network issues). JSON polling is simpler, more reliable for demos, and works offline. In production, I'd use MQTT over TLS with HiveMQ or AWS IoT Core."

### Q3: "How does the AI work?"
> "The 'AI' is a rule-based insights engine with statistical analysis. It compares current usage against rolling averages, detects anomalies using standard deviation, identifies peak hours, and calculates savings based on appliance efficiency ratings. It's lightweight but demonstrates AI concepts."

### Q4: "How would you scale this?"
> "1) Replace file polling with MQTT + WebSockets for real-time. 2) Add a backend (Node.js/Go) with TimescaleDB for time-series data. 3) Use TensorFlow.js for real ML anomaly detection. 4) Deploy on AWS IoT Core + React dashboard."

### Q5: "What sensors did you use?"
> "ACS712 Hall-effect current sensor for non-invasive current measurement, and a voltage divider for voltage sensing. The ESP32 reads analog values, calculates power using P=VI×power factor, and accumulates energy over time."

---

## 🔮 Future Improvements

- [ ] Real TensorFlow.js anomaly detection
- [ ] WebSocket upgrade for true real-time
- [ ] Historical data persistence (SQLite/InfluxDB)
- [ ] Mobile app (React Native/Flutter)
- [ ] Solar panel integration simulation
- [ ] Voice assistant integration (Alexa/Google)
- [ ] Carbon footprint tracking
- [ ] Multi-home support

---

## 📄 License

MIT License — free for personal and commercial use.

---

<div align="center">
  <h3>⚡ Built with passion for IoT & AI</h3>
  <p><i>Star ⭐ this repo if you found it helpful!</i></p>
</div>
