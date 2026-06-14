#!/usr/bin/env python3
"""
VOLTIX AI - Python Energy Simulation Engine
Generates realistic energy data matching Wokwi ESP32 behavior
Updates data/energy_data.json every 3 seconds for dashboard consumption
"""

import json
import time
import random
import os
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
DATA_FILE = "../data/energy_data.json"
UPDATE_INTERVAL = 3
SIMULATION_SPEED = 60

# Appliance Profiles
APPLIANCES = {
    "AC": {
        "base_current": 8.5,
        "variance": 1.2,
        "duty_cycle": 0.55,
        "power_factor": 0.85,
        "type": "motor",
        "startup_surge_prob": 0.04,
        "surge_multiplier": 2.5,
        "efficiency_rating": "B",
        "health": 100.0,
        "fault_prob": 0.02
    },
    "Refrigerator": {
        "base_current": 1.2,
        "variance": 0.3,
        "duty_cycle": 0.85,
        "power_factor": 0.90,
        "type": "compressor",
        "startup_surge_prob": 0.08,
        "surge_multiplier": 3.0,
        "efficiency_rating": "A+",
        "health": 92.0,
        "fault_prob": 0.01
    },
    "Washing Machine": {
        "base_current": 6.0,
        "variance": 2.0,
        "duty_cycle": 0.12,
        "power_factor": 0.80,
        "type": "motor",
        "startup_surge_prob": 0.15,
        "surge_multiplier": 2.8,
        "efficiency_rating": "A",
        "health": 88.0,
        "fault_prob": 0.03
    },
    "TV": {
        "base_current": 0.8,
        "variance": 0.1,
        "duty_cycle": 0.35,
        "power_factor": 0.95,
        "type": "electronics",
        "startup_surge_prob": 0.0,
        "surge_multiplier": 1.0,
        "efficiency_rating": "A++",
        "health": 98.0,
        "fault_prob": 0.005
    },
    "Lights": {
        "base_current": 0.5,
        "variance": 0.05,
        "duty_cycle": 0.65,
        "power_factor": 0.98,
        "type": "led",
        "startup_surge_prob": 0.0,
        "surge_multiplier": 1.0,
        "efficiency_rating": "A++",
        "health": 99.0,
        "fault_prob": 0.001
    }
}


class GridSimulator:
    def __init__(self):
        self.base_voltage = 230.0
        self.base_frequency = 50.0
        self.peak_hours = [(9, 11), (18, 22)]
        self.simulated_time = datetime.now().replace(hour=8, minute=0, second=0)

    def is_peak_hour(self):
        hour = self.simulated_time.hour
        return any(start <= hour <= end for start, end in self.peak_hours)

    def get_voltage(self):
        noise = random.uniform(-2.0, 2.0)
        peak_drop = -3.5 if self.is_peak_hour() else 0
        return round(self.base_voltage + noise + peak_drop, 1)

    def get_frequency(self):
        return round(self.base_frequency + random.uniform(-0.08, 0.08), 2)

    def tick(self, seconds):
        self.simulated_time += timedelta(seconds=seconds)


class ApplianceSimulator:
    def __init__(self, name, profile):
        self.name = name
        self.profile = profile
        self.is_on = False
        self.current = 0.0
        self.power = 0.0
        self.daily_wh = 0.0
        self.standby_power = random.uniform(2.0, 8.0)
        self.fault = False

    def update(self, voltage, is_peak):
        chance = self.profile["duty_cycle"]
        if is_peak and self.name == "AC":
            chance = min(0.95, chance * 1.6)

        if self.is_on:
            chance = 0.85
        else:
            chance = self.profile["duty_cycle"]

        self.is_on = random.random() < chance

        if self.is_on:
            noise = random.uniform(-self.profile["variance"], self.profile["variance"])
            self.current = self.profile["base_current"] + noise

            if self.profile["type"] in ["motor", "compressor"]:
                if random.random() < self.profile["startup_surge_prob"]:
                    self.current *= self.profile["surge_multiplier"]

            if random.random() < self.profile["fault_prob"]:
                self.current *= random.uniform(1.3, 1.8)
                self.profile["health"] -= random.uniform(0.5, 2.0)
                self.fault = True
            else:
                self.fault = False

            self.power = voltage * self.current * self.profile["power_factor"]
            self.daily_wh += (self.power * UPDATE_INTERVAL) / 3600
        else:
            self.current = 0.0
            self.power = self.standby_power
            self.daily_wh += (self.standby_power * UPDATE_INTERVAL) / 3600
            self.fault = False

        self.current = round(self.current, 2)
        self.power = round(self.power, 1)

    def get_efficiency_status(self):
        if self.profile["health"] > 90:
            return "Excellent"
        elif self.profile["health"] > 75:
            return "Good"
        elif self.profile["health"] > 50:
            return "Fair"
        return "Poor"


class VoltixSimulation:
    def __init__(self):
        self.grid = GridSimulator()
        self.appliances = {name: ApplianceSimulator(name, prof) 
                          for name, prof in APPLIANCES.items()}
        self.total_energy_kwh = 0.0
        self.daily_energy_kwh = 0.0
        self.peak_power = 0.0
        self.reading_count = 0
        self.history = []

        data_dir = os.path.dirname(DATA_FILE)
        if data_dir:
            Path(data_dir).mkdir(parents=True, exist_ok=True)

    def calculate_home_score(self, power, current):
        score = 82
        if power < 800:
            score += 12
        elif power < 1500:
            score += 6
        elif power > 3000:
            score -= 15
        if current > 15:
            score -= 10
        score += random.randint(-3, 3)
        return max(0, min(100, score))

    def generate_insights(self, power, appliances, home_score):
        insights = []
        total = sum(app.power for app in appliances.values())

        if total > 0:
            dominant = max(appliances.items(), key=lambda x: x[1].power)
            if dominant[1].power / total > 0.35:
                pct = round((dominant[1].power / total) * 100)
                insights.append(f"📊 {dominant[0]} uses {pct}% of current power")

        hour = datetime.now().hour
        if 18 <= hour <= 22 and power > 2000:
            insights.append("⚡ Peak hour detected — consider delaying heavy loads")

        if home_score < 70:
            insights.append("💡 Switch to LED bulbs to save ~Rs.200/month")
        elif power > 3000:
            insights.append("🌡️ AC at 24°C instead of 18°C saves 15% energy")

        for name, app in appliances.items():
            if app.fault:
                insights.append(f"🚨 {name} showing abnormal power draw!")
            if app.profile["health"] < 70:
                insights.append(f"⚠️ {name} efficiency declining — service recommended")

        if len(insights) < 3:
            insights.append("✅ All systems operating normally")

        return insights[:3]

    def predict_monthly_bill(self, daily_wh):
        daily_kwh = daily_wh / 1000
        projected_kwh = daily_kwh * 30

        if projected_kwh <= 100:
            bill = projected_kwh * 5.5
        elif projected_kwh <= 200:
            bill = 100 * 5.5 + (projected_kwh - 100) * 7.0
        else:
            bill = 100 * 5.5 + 100 * 7.0 + (projected_kwh - 200) * 8.5

        return round(bill, 2), round(projected_kwh, 2)

    def generate_alerts(self, power, current, appliances):
        alerts = []

        if power > 3500:
            alerts.append({
                "type": "danger",
                "icon": "🔥",
                "title": "High Power Usage",
                "message": f"{power}W exceeds safe threshold"
            })
        elif power > 2500:
            alerts.append({
                "type": "warning",
                "icon": "⚡",
                "title": "Elevated Consumption",
                "message": "Usage above normal levels"
            })

        for name, app in appliances.items():
            if app.fault:
                alerts.append({
                    "type": "danger",
                    "icon": "🚨",
                    "title": f"{name} Fault Detected",
                    "message": f"Abnormal draw: {app.current}A"
                })

        hour = datetime.now().hour
        if 0 <= hour <= 5 and power > 1500:
            alerts.append({
                "type": "info",
                "icon": "🌙",
                "title": "Night Usage Alert",
                "message": "Unusual consumption at night"
            })

        return alerts

    def generate_hourly_history(self):
        history = []
        for i in range(24):
            hour = (datetime.now().hour - i) % 24
            base = 400
            if 6 <= hour <= 9:
                base = 1800 + random.randint(-300, 300)
            elif 12 <= hour <= 14:
                base = 1200 + random.randint(-200, 200)
            elif 18 <= hour <= 22:
                base = 2500 + random.randint(-400, 400)
            elif 0 <= hour <= 5:
                base = 200 + random.randint(-50, 100)
            else:
                base = 600 + random.randint(-100, 200)
            history.append({
                "hour": f"{hour:02d}:00",
                "power": base,
                "energy_wh": round(base * random.uniform(0.8, 1.2), 1)
            })
        return list(reversed(history))

    def generate_daily_history(self):
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        history = []
        for i in range(7):
            idx = (datetime.now().weekday() - i) % 7
            base = 4.5 + random.uniform(-1.0, 2.0)
            if days[idx] in ["Sat", "Sun"]:
                base += 1.5
            history.append({
                "day": days[idx],
                "energy_kwh": round(max(1.0, base), 2),
                "cost": round(max(1.0, base) * 8.5, 2)
            })
        return list(reversed(history))

    def tick(self):
        voltage = self.grid.get_voltage()
        frequency = self.grid.get_frequency()
        is_peak = self.grid.is_peak_hour()

        total_current = 0.3
        total_power = 0.0

        for app in self.appliances.values():
            app.update(voltage, is_peak)
            total_current += app.current
            total_power += app.power

        total_power = round(total_power, 1)
        total_current = round(total_current, 2)

        energy_this_tick = (total_power * UPDATE_INTERVAL) / 3600000
        self.total_energy_kwh += energy_this_tick
        self.daily_energy_kwh += energy_this_tick
        self.reading_count += 1

        if total_power > self.peak_power:
            self.peak_power = total_power

        self.history.append({
            "time": time.time(),
            "power": total_power,
            "voltage": voltage,
            "current": total_current
        })
        if len(self.history) > 100:
            self.history.pop(0)

        home_score = self.calculate_home_score(total_power, total_current)
        insights = self.generate_insights(total_power, self.appliances, home_score)
        monthly_bill, projected_kwh = self.predict_monthly_bill(self.daily_energy_kwh * 1000)
        alerts = self.generate_alerts(total_power, total_current, self.appliances)

        data = {
            "timestamp": datetime.now().isoformat(),
            "simulated_time": self.grid.simulated_time.strftime("%H:%M:%S"),
            "metrics": {
                "voltage": voltage,
                "current": total_current,
                "power": total_power,
                "frequency": frequency,
                "power_factor": 0.87,
                "energy_kwh": round(self.total_energy_kwh, 4),
                "daily_kwh": round(self.daily_energy_kwh, 4)
            },
            "appliances": {
                name: {
                    "status": "ON" if app.is_on else "OFF",
                    "current": app.current,
                    "power": app.power,
                    "daily_wh": round(app.daily_wh, 2),
                    "efficiency": app.get_efficiency_status(),
                    "health": round(app.profile["health"], 1),
                    "fault": app.fault,
                    "rating": app.profile["efficiency_rating"]
                }
                for name, app in self.appliances.items()
            },
            "home_score": home_score,
            "score_label": self._get_score_label(total_power),
            "insights": insights,
            "alerts": alerts,
            "billing": {
                "daily_cost": round((self.daily_energy_kwh * 1000 / 1000) * 8.5, 2),
                "monthly_estimate": monthly_bill,
                "projected_kwh": projected_kwh,
                "rate_per_unit": 8.5
            },
            "history": {
                "hourly": self.generate_hourly_history(),
                "daily": self.generate_daily_history()
            },
            "system": {
                "peak_power": self.peak_power,
                "reading_count": self.reading_count,
                "uptime_sec": self.reading_count * UPDATE_INTERVAL
            }
        }

        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)

        self.grid.tick(UPDATE_INTERVAL * SIMULATION_SPEED)

        return data

    def _get_score_label(self, power):
        if power < 1000:
            return "Excellent"
        elif power < 2000:
            return "Good"
        elif power < 3000:
            return "Fair"
        return "Poor"

    def run(self):
        print("=======================================================")
        print("  VOLTIX AI - Energy Simulation Engine Running")
        print("  Data updates every 3 seconds -> ../data/energy_data.json")
        print("  Press Ctrl+C to stop")
        print("=======================================================")
        print("")

        try:
            while True:
                data = self.tick()
                p = data["metrics"]["power"]
                s = data["home_score"]
                a = len(data["alerts"])
                i = len(data["insights"])
                t = data["simulated_time"]
                print(f"[{t}] Power: {p:>6}W | Score: {s:>2}/100 | Alerts: {a} | Insights: {i}")
                time.sleep(UPDATE_INTERVAL)
        except KeyboardInterrupt:
            print("\n\nSimulation stopped. Data saved.")


if __name__ == "__main__":
    sim = VoltixSimulation()
    sim.run()
