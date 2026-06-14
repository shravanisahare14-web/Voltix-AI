# Voltix AI Documentation

## Project Explanation

### What is a Smart Home Energy Monitoring System?
A system that tracks electricity consumption in real-time, identifies which appliances use the most power, detects faults, and helps reduce waste.

### Problem It Solves
- Rising electricity bills with no visibility
- Wasted standby power
- Undetected appliance faults
- No data to optimize usage

### Why Energy Monitoring Matters
- Average household wastes 10-20% electricity
- Peak-hour usage costs 2-3x more
- Faulty appliances can consume 30%+ extra power
- Carbon footprint awareness for sustainability

### How Homeowners Use It
- Track which room/appliance costs the most
- Set budget alerts
- Get AI tips to reduce bills
- Monitor appliance health

### How Industries Use Similar Systems
- Smart buildings use BMS (Building Management Systems)
- Factories use SCADA for energy monitoring
- Solar companies track production vs consumption
- Utilities use smart meters for billing

## Technical Workflow

```
Current Sensor → ESP32 → Energy Calculation → JSON Data
                                    ↓
                            Dashboard (HTML/CSS/JS)
                                    ↓
                    Charts | AI Insights | Alerts | Reports
```

## Simulation vs Hardware

| Aspect | Simulation (Wokwi) | Real Hardware |
|--------|-------------------|---------------|
| Sensors | Potentiometers | ACS712, ZMPT101B |
| Power | Virtual | Actual 5V/3.3V |
| Data | JSON files | Serial/WiFi/MQTT |
| Cost | Free | ~₹2000-3000 |
| Accuracy | Configurable | Real measurements |

## Data Format

### current_data.json
```json
{
  "timestamp": 1700000000000,
  "voltage": 230.5,
  "current": 5.234,
  "power": 1024.5,
  "energy_today_kwh": 3.456,
  "home_score": 87,
  "appliances": [...],
  "ai_insights": [...],
  "alerts": [...]
}
```

## Future Improvements
- [ ] Real ACS712 hardware integration
- [ ] WiFi MQTT for cloud connectivity
- [ ] Mobile app (React Native)
- [ ] Machine learning for predictions
- [ ] Solar panel integration
- [ ] Smart home automation (Home Assistant)
- [ ] Voice assistant integration (Alexa/Google)
