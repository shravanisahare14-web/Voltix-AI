#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║           VOLTIX AI - PYTHON SIMULATION ENGINE                   ║
║                                                                  ║
║  Simulates the exact behavior of the Wokwi ESP32 firmware        ║
║  Generates realistic energy data with appliance-level detail     ║
║  Outputs JSON data files consumed by the premium dashboard       ║
║                                                                  ║
║  Run: python simulation.py                                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import json
import random
import math
import time
import os
from datetime import datetime, timedelta
from pathlib import Path
from threading import Thread, Lock
import csv

# ─── Configuration ───────────────────────────────────────────────
DATA_DIR = Path(__file__).parent.parent / "data"
UPDATE_INTERVAL = 3  # seconds (matches Wokwi)
SIMULATION_SPEED = 1.0  # 1.0 = real-time, 10.0 = 10x faster for testing

# Grid parameters
VOLTAGE_MIN = 180.0
VOLTAGE_MAX = 260.0
CURRENT_MAX = 15.0
FREQUENCY = 50.0
POWER_FACTOR = 0.85
COST_PER_KWH = 8.5  # INR

# Appliance profiles (base power in kW, variation, typical usage patterns)
APPLIANCE_PROFILES = {
    "AC": {
        "base_power": 2.5,
        "variation": 0.5,
        "duty_cycle": 0.7,
        "peak_hours": [12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
        "category": "cooling"
    },
    "Refrigerator": {
        "base_power": 0.15,
        "variation": 0.05,
        "duty_cycle": 0.95,
        "peak_hours": [],
        "category": "essential"
    },
    "Washing Machine": {
        "base_power": 0.8,
        "variation": 0.3,
        "duty_cycle": 0.15,
        "peak_hours": [7, 8, 18, 19, 20],
        "category": "laundry"
    },
    "TV": {
        "base_power": 0.12,
        "variation": 0.02,
        "duty_cycle": 0.4,
        "peak_hours": [19, 20, 21, 22, 23],
        "category": "entertainment"
    },
    "Lights": {
        "base_power": 0.08,
        "variation": 0.02,
        "duty_cycle": 0.3,
        "peak_hours": [18, 19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5, 6],
        "category": "lighting"
    },
    "Water Heater": {
        "base_power": 2.0,
        "variation": 0.2,
        "duty_cycle": 0.2,
        "peak_hours": [6, 7, 19, 20, 21],
        "category": "heating"
    },
    "Microwave": {
        "base_power": 1.2,
        "variation": 0.1,
        "duty_cycle": 0.05,
        "peak_hours": [8, 9, 12, 13, 19, 20],
        "category": "kitchen"
    },
    "Fan": {
        "base_power": 0.075,
        "variation": 0.01,
        "duty_cycle": 0.6,
        "peak_hours": [12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
        "category": "cooling"
    }
}


class Appliance:
    """Represents a single appliance with realistic behavior"""

    def __init__(self, name, profile):
        self.name = name
        self.base_power = profile["base_power"]
        self.variation = profile["variation"]
        self.duty_cycle = profile["duty_cycle"]
        self.peak_hours = profile["peak_hours"]
        self.category = profile["category"]

        self.is_on = False
        self.current_consumption = 0.0
        self.energy_today = 0.0
        self.energy_total = 0.0
        self.cost_today = 0.0
        self.runtime_today = 0.0
        self.fault_probability = 0.001
        self.is_faulty = False
        self.fault_type = None

        # Health metrics
        self.efficiency_history = []
        self.health_score = 100

    def update(self, hour, dt_seconds):
        """Update appliance state based on time and usage patterns"""

        # Determine if appliance should be on
        should_be_on = False

        if self.peak_hours and hour in self.peak_hours:
            should_be_on = random.random() < (self.duty_cycle * 1.5)
        else:
            should_be_on = random.random() < self.duty_cycle

        # Washing machine has special behavior (runs in cycles)
        if self.name == "Washing Machine":
            if should_be_on and not self.is_on:
                self.is_on = True
                self.cycle_start = time.time()
            elif self.is_on and time.time() - getattr(self, 'cycle_start', 0) > 1800:
                self.is_on = False
        else:
            self.is_on = should_be_on

        # Simulate faults (1 in 1000 chance per update)
        if not self.is_faulty and random.random() < self.fault_probability:
            self.is_faulty = True
            self.fault_type = random.choice([
                "compressor_wear", "motor_degradation", "thermostat_drift",
                "capacitor_failure", "bearing_wear"
            ])

        # Calculate consumption
        if self.is_on:
            variation = random.uniform(-self.variation, self.variation)
            base = self.base_power + variation

            # Fault increases consumption
            if self.is_faulty:
                base *= random.uniform(1.2, 1.5)

            self.current_consumption = max(0, base)

            # Update energy and cost
            dt_hours = dt_seconds / 3600.0
            energy = self.current_consumption * dt_hours
            self.energy_today += energy
            self.energy_total += energy
            self.cost_today += energy * COST_PER_KWH
            self.runtime_today += dt_seconds

            # Update efficiency history
            efficiency = self.base_power / max(self.current_consumption, 0.001)
            self.efficiency_history.append(efficiency)
            if len(self.efficiency_history) > 100:
                self.efficiency_history.pop(0)
        else:
            self.current_consumption = 0.0

            # Standby power
            standby = self.base_power * 0.02
            dt_hours = dt_seconds / 3600.0
            self.energy_today += standby * dt_hours
            self.cost_today += standby * dt_hours * COST_PER_KWH

        # Update health score
        if self.efficiency_history:
            avg_eff = sum(self.efficiency_history) / len(self.efficiency_history)
            self.health_score = max(0, min(100, int(avg_eff * 100)))
            if self.is_faulty:
                self.health_score = max(0, self.health_score - 20)

    def get_efficiency_label(self):
        """Return efficiency label"""
        if self.health_score >= 90:
            return "Excellent"
        elif self.health_score >= 75:
            return "Good"
        elif self.health_score >= 60:
            return "Fair"
        elif self.health_score >= 40:
            return "Poor"
        else:
            return "Critical"

    def reset_daily(self):
        """Reset daily counters"""
        self.energy_today = 0.0
        self.cost_today = 0.0
        self.runtime_today = 0.0

    def to_dict(self):
        return {
            "name": self.name,
            "status": "ON" if self.is_on else "OFF",
            "consumption_kw": round(self.current_consumption, 3),
            "energy_today_kwh": round(self.energy_today, 4),
            "cost_today": round(self.cost_today, 2),
            "efficiency": self.get_efficiency_label(),
            "health_score": self.health_score,
            "is_faulty": self.is_faulty,
            "fault_type": self.fault_type,
            "runtime_today_min": round(self.runtime_today / 60, 1),
            "category": self.category
        }


class EnergySimulator:
    """Main simulation engine that replicates Wokwi ESP32 behavior"""

    def __init__(self):
        self.appliances = {name: Appliance(name, profile) 
                          for name, profile in APPLIANCE_PROFILES.items()}

        self.voltage = 230.0
        self.current = 0.0
        self.power = 0.0
        self.energy_total_kwh = 0.0
        self.energy_today_kwh = 0.0
        self.frequency = 50.0
        self.power_factor = 0.85
        self.temperature = 25.0
        self.humidity = 50.0
        self.motion_detected = False
        self.alert_level = 0
        self.home_score = 87
        self.green_score = 82

        self.hourly_data = []
        self.daily_data = []
        self.weekly_data = []
        self.monthly_data = []

        self.current_hour = datetime.now().hour
        self.current_day = datetime.now().day

        self.lock = Lock()
        self.running = False
        self.simulation_thread = None

        # Historical data for trends
        self._generate_historical_data()

    def _generate_historical_data(self):
        """Generate realistic historical data for charts"""
        now = datetime.now()

        # Hourly data (last 24 hours)
        for i in range(24):
            hour = (now.hour - i) % 24
            base_load = 0.5 + 0.3 * math.sin(2 * math.pi * hour / 24)
            if 18 <= hour <= 22:
                base_load += 1.5
            if 6 <= hour <= 9:
                base_load += 0.8
            self.hourly_data.append({
                "hour": hour,
                "energy_kwh": round(base_load + random.uniform(-0.1, 0.1), 3),
                "cost": round((base_load + random.uniform(-0.1, 0.1)) * COST_PER_KWH, 2)
            })
        self.hourly_data.reverse()

        # Daily data (last 7 days)
        for i in range(7):
            day = now - timedelta(days=i)
            base = 8.0 + random.uniform(-2, 3)
            self.daily_data.append({
                "date": day.strftime("%Y-%m-%d"),
                "day_name": day.strftime("%a"),
                "energy_kwh": round(base, 2),
                "cost": round(base * COST_PER_KWH, 2)
            })
        self.daily_data.reverse()

        # Weekly data (last 4 weeks)
        for i in range(4):
            self.weekly_data.append({
                "week": f"Week {4-i}",
                "energy_kwh": round(50 + random.uniform(-10, 15), 2),
                "cost": round((50 + random.uniform(-10, 15)) * COST_PER_KWH, 2)
            })
        self.weekly_data.reverse()

        # Monthly data (last 6 months)
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        for i in range(6):
            idx = (now.month - 1 - i) % 12
            self.monthly_data.append({
                "month": months[idx],
                "energy_kwh": round(200 + random.uniform(-30, 50), 2),
                "cost": round((200 + random.uniform(-30, 50)) * COST_PER_KWH, 2)
            })
        self.monthly_data.reverse()

    def _read_sensors(self):
        """Simulate sensor readings exactly like Wokwi"""
        # Voltage with realistic grid fluctuations
        self.voltage = 230.0 + random.uniform(-15, 15) + 5 * math.sin(time.time() / 60)
        self.voltage = max(VOLTAGE_MIN, min(VOLTAGE_MAX, self.voltage))

        # Current based on active appliances
        total_appliance_power = sum(a.current_consumption for a in self.appliances.values())
        self.current = (total_appliance_power * 1000) / max(self.voltage, 1) / self.power_factor
        self.current += random.uniform(-0.05, 0.05)
        self.current = max(0, min(CURRENT_MAX, self.current))

        # Power
        self.power = self.voltage * self.current * self.power_factor

        # Frequency (slight variation)
        self.frequency = 50.0 + random.uniform(-0.2, 0.2)

        # Environmental sensors
        self.temperature = 25.0 + 5 * math.sin(2 * math.pi * datetime.now().hour / 24) + random.uniform(-1, 1)
        self.humidity = 50.0 + 10 * math.cos(2 * math.pi * datetime.now().hour / 24) + random.uniform(-3, 3)
        self.humidity = max(20, min(90, self.humidity))

        # Motion sensor
        self.motion_detected = random.random() < 0.3

    def _calculate_energy(self, dt_seconds):
        """Calculate energy consumption"""
        dt_hours = dt_seconds / 3600.0
        energy = (self.power / 1000.0) * dt_hours
        self.energy_total_kwh += energy
        self.energy_today_kwh += energy
        return energy

    def _determine_alert_level(self):
        """Determine system alert level"""
        if self.power > 3500 or self.voltage > 255 or self.voltage < 190:
            self.alert_level = 2  # Critical
        elif self.power > 2500 or self.current > 12:
            self.alert_level = 1  # Warning
        else:
            self.alert_level = 0  # Normal

    def _calculate_home_score(self):
        """Calculate overall home energy score"""
        score = 100

        # Penalty for high power
        if self.power > 3000:
            score -= 15
        elif self.power > 2000:
            score -= 8

        # Penalty for voltage issues
        if self.voltage < 200 or self.voltage > 250:
            score -= 10

        # Penalty for alerts
        if self.alert_level == 2:
            score -= 25
        elif self.alert_level == 1:
            score -= 10

        # Penalty for high daily cost
        daily_cost = self.energy_today_kwh * COST_PER_KWH
        if daily_cost > 80:
            score -= 10
        elif daily_cost > 50:
            score -= 5

        # Bonus for efficient appliances
        efficient_count = sum(1 for a in self.appliances.values() 
                             if a.get_efficiency_label() in ["Excellent", "Good"])
        score += efficient_count * 2

        # Fault penalty
        faulty_count = sum(1 for a in self.appliances.values() if a.is_faulty)
        score -= faulty_count * 15

        self.home_score = max(0, min(100, score))

        # Green score correlates with home score
        self.green_score = max(30, min(95, self.home_score - 5 + random.randint(-5, 5)))

    def _generate_ai_insights(self):
        """Generate AI-powered insights"""
        insights = []

        # Usage comparison
        yesterday_avg = sum(d["energy_kwh"] for d in self.daily_data[-2:]) / 2 if len(self.daily_data) >= 2 else 8
        today_current = self.energy_today_kwh
        if today_current > yesterday_avg * 1.15:
            diff = ((today_current - yesterday_avg) / yesterday_avg) * 100
            insights.append({
                "type": "warning",
                "icon": "trending_up",
                "title": "Usage Spike Detected",
                "message": f"Your energy usage is {diff:.0f}% higher than yesterday at this time.",
                "severity": "high"
            })

        # Appliance-specific insights
        for name, app in self.appliances.items():
            if app.is_on and app.current_consumption > app.base_power * 1.3:
                insights.append({
                    "type": "alert",
                    "icon": "warning",
                    "title": f"{name} Anomaly",
                    "message": f"Your {name} is consuming {((app.current_consumption/app.base_power - 1)*100):.0f}% more power than normal.",
                    "severity": "medium"
                })

            if app.is_faulty:
                insights.append({
                    "type": "critical",
                    "icon": "error",
                    "title": f"{name} Fault Detected",
                    "message": f"Possible {app.fault_type.replace('_', ' ')} detected in {name}. Schedule maintenance.",
                    "severity": "critical"
                })

        # Cost saving tip
        peak_usage = sum(1 for h in self.hourly_data[-6:] if h["energy_kwh"] > 1.5)
        if peak_usage >= 3:
            savings = peak_usage * 15
            insights.append({
                "type": "tip",
                "icon": "savings",
                "title": "Peak Hour Optimization",
                "message": f"You can save ₹{savings:.0f}/month by reducing usage during peak hours (6-10 PM).",
                "severity": "low"
            })

        # Carbon footprint insight
        co2 = self.energy_today_kwh * 0.82
        if co2 > 5:
            insights.append({
                "type": "eco",
                "icon": "eco",
                "title": "Carbon Footprint Alert",
                "message": f"Today's CO₂ emissions: {co2:.1f} kg. Consider using solar during peak hours.",
                "severity": "medium"
            })

        return insights[:5]  # Max 5 insights

    def _generate_alerts(self):
        """Generate smart alerts"""
        alerts = []

        if self.alert_level == 2:
            alerts.append({
                "type": "critical",
                "title": "High Power Usage Detected",
                "message": f"Total power consumption is {self.power:.0f}W. Immediate attention required.",
                "timestamp": datetime.now().isoformat()
            })

        if self.alert_level == 1:
            alerts.append({
                "type": "warning",
                "title": "Elevated Power Usage",
                "message": f"Power at {self.power:.0f}W. Consider turning off non-essential appliances.",
                "timestamp": datetime.now().isoformat()
            })

        # Night-time anomaly
        hour = datetime.now().hour
        if (0 <= hour <= 5) and self.power > 500:
            alerts.append({
                "type": "warning",
                "title": "Unusual Night-Time Consumption",
                "message": f"High power ({self.power:.0f}W) detected at {hour}:00. Check for forgotten appliances.",
                "timestamp": datetime.now().isoformat()
            })

        # Appliance-specific alerts
        for name, app in self.appliances.items():
            if app.is_faulty:
                alerts.append({
                    "type": "critical",
                    "title": f"{name} Health Critical",
                    "message": f"{name} health score dropped to {app.health_score}%. Maintenance recommended.",
                    "timestamp": datetime.now().isoformat()
                })

        return alerts

    def _update_historical_data(self):
        """Update historical data arrays"""
        now = datetime.now()

        # Update hourly data
        if len(self.hourly_data) >= 24:
            self.hourly_data.pop(0)
        self.hourly_data.append({
            "hour": now.hour,
            "energy_kwh": round(self.energy_today_kwh / max(now.hour, 1), 3),
            "cost": round((self.energy_today_kwh / max(now.hour, 1)) * COST_PER_KWH, 2)
        })

        # Check for day change
        if now.day != self.current_day:
            self.current_day = now.day

            # Archive daily data
            if len(self.daily_data) >= 7:
                self.daily_data.pop(0)
            self.daily_data.append({
                "date": (now - timedelta(days=1)).strftime("%Y-%m-%d"),
                "day_name": (now - timedelta(days=1)).strftime("%a"),
                "energy_kwh": round(self.energy_today_kwh, 2),
                "cost": round(self.energy_today_kwh * COST_PER_KWH, 2)
            })

            # Reset daily counters
            self.energy_today_kwh = 0.0
            for app in self.appliances.values():
                app.reset_daily()

    def _calculate_bill_prediction(self):
        """Predict monthly bill"""
        now = datetime.now()
        days_in_month = 30
        days_elapsed = now.day

        if days_elapsed == 0:
            days_elapsed = 1

        avg_daily = self.energy_today_kwh  # Use today's as proxy
        # Better: use average of available daily data
        if self.daily_data:
            avg_daily = sum(d["energy_kwh"] for d in self.daily_data) / len(self.daily_data)

        projected_monthly = avg_daily * days_in_month
        current_month = self.energy_today_kwh + sum(d["energy_kwh"] for d in self.daily_data[-days_elapsed+1:])

        return {
            "current_estimate": round(current_month * COST_PER_KWH, 2),
            "end_of_month_prediction": round(projected_monthly * COST_PER_KWH, 2),
            "daily_cost": round(avg_daily * COST_PER_KWH, 2),
            "weekly_cost": round(avg_daily * 7 * COST_PER_KWH, 2),
            "projected_kwh": round(projected_monthly, 2),
            "budget_status": "under_budget" if projected_monthly * COST_PER_KWH < 2000 else "over_budget"
        }

    def _calculate_sustainability(self):
        """Calculate sustainability metrics"""
        co2_today = self.energy_today_kwh * 0.82  # kg CO2 per kWh (India grid average)
        co2_monthly = co2_today * 30
        trees_needed = co2_monthly / 21.0  # One tree absorbs ~21kg CO2/year

        return {
            "carbon_footprint_today_kg": round(co2_today, 2),
            "carbon_footprint_monthly_kg": round(co2_monthly, 2),
            "trees_equivalent": round(trees_needed, 2),
            "green_score": self.green_score,
            "comparison_text": f"{co2_today:.1f} kg CO₂ today = driving {co2_today * 4:.0f} km"
        }

    def step(self, dt_seconds=3):
        """Execute one simulation step"""
        with self.lock:
            now = datetime.now()
            hour = now.hour

            # Update all appliances
            for app in self.appliances.values():
                app.update(hour, dt_seconds)

            # Read sensors
            self._read_sensors()

            # Calculate energy
            self._calculate_energy(dt_seconds)

            # Determine alerts
            self._determine_alert_level()

            # Calculate scores
            self._calculate_home_score()

            # Update historical data
            self._update_historical_data()

            # Generate outputs
            data = self.get_current_data()

            return data

    def get_current_data(self):
        """Get complete current state as dictionary"""
        now = datetime.now()

        active_appliances = [a for a in self.appliances.values() if a.is_on]
        total_appliance_power = sum(a.current_consumption for a in self.appliances.values())

        return {
            "timestamp": int(time.time() * 1000),
            "datetime": now.isoformat(),
            "voltage": round(self.voltage, 2),
            "current": round(self.current, 3),
            "power": round(self.power, 2),
            "energy_total_kwh": round(self.energy_total_kwh, 6),
            "energy_today_kwh": round(self.energy_today_kwh, 4),
            "frequency": round(self.frequency, 1),
            "power_factor": round(self.power_factor, 2),
            "temperature": round(self.temperature, 1),
            "humidity": round(self.humidity, 1),
            "motion_detected": self.motion_detected,
            "alert_level": self.alert_level,
            "home_score": self.home_score,
            "green_score": self.green_score,
            "active_appliances_count": len(active_appliances),
            "total_appliance_power_kw": round(total_appliance_power, 3),
            "appliances": [a.to_dict() for a in self.appliances.values()],
            "ai_insights": self._generate_ai_insights(),
            "alerts": self._generate_alerts(),
            "bill_prediction": self._calculate_bill_prediction(),
            "sustainability": self._calculate_sustainability(),
            "hourly_data": self.hourly_data,
            "daily_data": self.daily_data,
            "weekly_data": self.weekly_data,
            "monthly_data": self.monthly_data,
            "cost_per_kwh": COST_PER_KWH
        }

    def save_to_json(self, data=None):
        """Save current data to JSON file for dashboard"""
        if data is None:
            data = self.get_current_data()

        DATA_DIR.mkdir(parents=True, exist_ok=True)

        # Main data file (overwritten each update)
        with open(DATA_DIR / "current_data.json", "w") as f:
            json.dump(data, f, indent=2)

        # Historical log (appended)
        log_entry = {
            "timestamp": data["timestamp"],
            "voltage": data["voltage"],
            "current": data["current"],
            "power": data["power"],
            "energy_today_kwh": data["energy_today_kwh"],
            "home_score": data["home_score"]
        }

        log_file = DATA_DIR / "history_log.json"
        history = []
        if log_file.exists():
            try:
                with open(log_file, "r") as f:
                    history = json.load(f)
            except:
                history = []

        history.append(log_entry)
        # Keep last 1000 entries
        if len(history) > 1000:
            history = history[-1000:]

        with open(log_file, "w") as f:
            json.dump(history, f, indent=2)

        # CSV log for reports
        csv_file = DATA_DIR / "energy_log.csv"
        file_exists = csv_file.exists()
        with open(csv_file, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["timestamp", "datetime", "voltage", "current", "power", 
                               "energy_today_kwh", "home_score", "alert_level"])
            writer.writerow([
                data["timestamp"], data["datetime"], data["voltage"], 
                data["current"], data["power"], data["energy_today_kwh"],
                data["home_score"], data["alert_level"]
            ])

        return data

    def run(self):
        """Run the simulation loop"""
        self.running = True
        print("╔═══════════════════════════════════════════════════════════════╗")
        print("║           VOLTIX AI SIMULATION ENGINE STARTED                 ║")
        print("║                                                               ║")
        print("║  Data updates every 3 seconds → data/current_data.json        ║")
        print("║  Dashboard reads from: data/current_data.json                 ║")
        print("╚═══════════════════════════════════════════════════════════════╝\n")

        while self.running:
            data = self.step(UPDATE_INTERVAL)
            self.save_to_json(data)

            # Print summary
            print(f"[{data['datetime']}] Power: {data['power']:.1f}W | "
                  f"Score: {data['home_score']}/100 | "
                  f"Alerts: {len(data['alerts'])} | "
                  f"Active: {data['active_appliances_count']} appliances")

            time.sleep(UPDATE_INTERVAL / SIMULATION_SPEED)

    def start(self):
        """Start simulation in background thread"""
        self.simulation_thread = Thread(target=self.run, daemon=True)
        self.simulation_thread.start()
        return self

    def stop(self):
        """Stop simulation"""
        self.running = False
        if self.simulation_thread:
            self.simulation_thread.join(timeout=5)


# ─── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    sim = EnergySimulator()
    try:
        sim.run()
    except KeyboardInterrupt:
        print("\n\nShutting down Voltix AI Simulation...")
        sim.stop()
        print("Simulation stopped. Data saved to data/ directory.")
