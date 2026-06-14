// ============================================
// VOLTIX AI - Wokwi ESP32 Energy Monitor
// Simulates real appliance behavior for demo
// ============================================

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi Credentials (Wokwi default gateway)
const char* ssid = "Wokwi-GUEST";
const char* password = "";

// Simulated sensor pins
#define ACS712_PIN 34
#define VOLTAGE_PIN 35
#define RELAY_PIN 25
#define BUZZER_PIN 26
#define LED_PIN 27

// Appliance simulation states
float voltage = 230.0;
float current = 0.0;
float power = 0.0;
float energy_kwh = 0.0;
float frequency = 50.0;
float power_factor = 0.85;

// Appliance profiles (realistic consumption patterns)
struct Appliance {
  const char* name;
  float base_current;
  float variance;
  float duty_cycle;  // 0-1, how often it's "on"
  bool is_on;
  float consumption_today;
};

Appliance appliances[] = {
  {"AC", 8.5, 1.2, 0.6, false, 0},
  {"Refrigerator", 1.2, 0.3, 0.9, false, 0},
  {"Washing Machine", 6.0, 2.0, 0.15, false, 0},
  {"TV", 0.8, 0.1, 0.4, false, 0},
  {"Lights", 0.5, 0.1, 0.7, false, 0}
};

const int NUM_APPLIANCES = 5;
unsigned long lastUpdate = 0;
unsigned long lastEnergyCalc = 0;
unsigned long simulationStart = 0;

// Alert thresholds
float HIGH_USAGE_THRESHOLD = 3000.0;  // Watts
float FAULT_THRESHOLD = 15.0;         // Amps abnormal spike

void setup() {
  Serial.begin(115200);
  delay(1000);

  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);

  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected! IP: " + WiFi.localIP().toString());

  simulationStart = millis();
  lastEnergyCalc = millis();

  Serial.println("\n╔══════════════════════════════════════╗");
  Serial.println("║     ⚡ VOLTIX AI ENERGY MONITOR     ║");
  Serial.println("║     Wokwi Simulation Started        ║");
  Serial.println("╚══════════════════════════════════════╝");
}

void loop() {
  unsigned long now = millis();

  // Update every 3 seconds (matches dashboard poll rate)
  if (now - lastUpdate >= 3000) {
    lastUpdate = now;

    simulateRealWorldBehavior();
    calculateEnergy();
    detectAnomalies();
    printSerialDashboard();

    // In real scenario, would send to cloud
    // Here we just output JSON to Serial for Python sim to read pattern
  }
}

void simulateRealWorldBehavior() {
  // Time-based usage patterns (simulated day cycle)
  unsigned long elapsed = millis() - simulationStart;
  float hour_of_day = fmod(elapsed / 3600000.0, 24.0);  // Simulated hour

  // Peak hours: 9-11 AM, 6-10 PM
  bool is_peak = (hour_of_day >= 9 && hour_of_day <= 11) || 
                 (hour_of_day >= 18 && hour_of_day <= 22);

  float total_current = 0;

  for (int i = 0; i < NUM_APPLIANCES; i++) {
    // Random on/off based on duty cycle and time of day
    float active_chance = appliances[i].duty_cycle;
    if (is_peak && i == 0) active_chance *= 1.5;  // AC more likely in peak

    appliances[i].is_on = (random(100) < (active_chance * 100));

    if (appliances[i].is_on) {
      // Add realistic noise and occasional spikes
      float noise = (random(-30, 30) / 100.0) * appliances[i].variance;
      float appliance_current = appliances[i].base_current + noise;

      // Simulate startup surge for motors (AC, Washing Machine)
      if (i == 0 || i == 2) {
        if (random(100) < 5) appliance_current *= 2.5;  // 5% chance of surge
      }

      appliances[i].consumption_today += (appliance_current * voltage * 3.0 / 3600000.0); // 3 sec interval
      total_current += appliance_current;
    }
  }

  // Add small base load (always-on devices)
  total_current += 0.3;

  // Voltage fluctuation (realistic grid behavior)
  voltage = 230.0 + (random(-20, 20) / 10.0);
  if (is_peak) voltage -= 5.0;  // Voltage drop during peak

  current = total_current;
  power = voltage * current * power_factor;

  // Frequency slight variation
  frequency = 50.0 + (random(-5, 5) / 100.0);
}

void calculateEnergy() {
  unsigned long now = millis();
  float hours = (now - lastEnergyCalc) / 3600000.0;
  lastEnergyCalc = now;

  energy_kwh += (power * hours) / 1000.0;
}

void detectAnomalies() {
  if (power > HIGH_USAGE_THRESHOLD) {
    digitalWrite(LED_PIN, HIGH);
    digitalWrite(BUZZER_PIN, HIGH);
    delay(100);
    digitalWrite(BUZZER_PIN, LOW);
  } else {
    digitalWrite(LED_PIN, LOW);
  }

  // Simulate relay trip on overload
  if (current > 20.0) {
    digitalWrite(RELAY_PIN, LOW);  // Cut power
    Serial.println("🚨 RELAY TRIPPED: Overload detected!");
  } else {
    digitalWrite(RELAY_PIN, HIGH);
  }
}

void printSerialDashboard() {
  StaticJsonDocument<1024> doc;

  doc["timestamp"] = millis();
  doc["voltage"] = round(voltage * 10) / 10.0;
  doc["current"] = round(current * 100) / 100.0;
  doc["power"] = round(power * 10) / 10.0;
  doc["energy_kwh"] = round(energy_kwh * 1000) / 1000.0;
  doc["frequency"] = round(frequency * 100) / 100.0;
  doc["power_factor"] = power_factor;
  doc["home_score"] = calculateHomeScore();

  JsonArray apps = doc.createNestedArray("appliances");
  for (int i = 0; i < NUM_APPLIANCES; i++) {
    JsonObject app = apps.createNestedObject();
    app["name"] = appliances[i].name;
    app["status"] = appliances[i].is_on ? "ON" : "OFF";
    app["consumption_wh"] = round(appliances[i].consumption_today * 1000);
    app["efficiency"] = appliances[i].is_on ? "Good" : "Standby";
  }

  String output;
  serializeJson(doc, output);
  Serial.println(output);
}

int calculateHomeScore() {
  // Score based on efficiency
  int score = 85;
  if (power < 500) score += 10;
  else if (power > 2500) score -= 15;
  if (current > 12) score -= 10;
  return constrain(score, 0, 100);
}
