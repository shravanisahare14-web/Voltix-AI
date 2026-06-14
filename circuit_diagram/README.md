# Circuit Diagram — Voltix AI

## ESP32 DevKit C v4 Pinout

```
┌─────────────────────────────────────────────────────────────┐
│                    ESP32 DEVKIT C V4                          │
│                                                               │
│  EN          GPIO23    GPIO22    GPIO1    GPIO3    GPIO21    │
│  GPIO36      GPIO39    GPIO34    GPIO35   GPIO32   GPIO33    │
│  GPIO25      GPIO26    GPIO27    GPIO14   GPIO12   GPIO13    │
│  GPIO9       GPIO10    GPIO11    GPIO5    GPIO6    GPIO7     │
│  GPIO15      GPIO2     GPIO0     GPIO4    GPIO16   GPIO17    │
│  GPIO5V      GND       3V3       RST     GPIO18   GPIO19    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Component Wiring Table

| Component | ESP32 Pin | Connection | Notes |
|-----------|-----------|------------|-------|
| **Potentiometer 1** (Voltage) | GPIO 34 | SIG | Simulates 180-260V AC |
| **Potentiometer 2** (Current) | GPIO 35 | SIG | Simulates 0-15A AC |
| **Red LED** | GPIO 25 | Anode (+) | Critical alert indicator |
| **Yellow LED** | GPIO 26 | Anode (+) | Warning indicator |
| **Green LED** | GPIO 27 | Anode (+) | Normal status |
| **Buzzer** | GPIO 14 | Positive | Audio alerts |
| **LCD I2C** | GPIO 21 | SDA | 16x2 I2C display |
| **LCD I2C** | GPIO 22 | SCL | 16x2 I2C display |
| **DHT22** | GPIO 15 | DATA | Temp & humidity |
| **PIR Sensor** | GPIO 4 | OUT | Motion detection |
| **Power** | 3V3 | VCC | All sensors VCC |
| **Ground** | GND | GND | All sensors GND |

## Resistor Values
- LEDs: 220Ω current limiting resistors
- DHT22: 10kΩ pull-up (built-in on module)

## Power Supply
- ESP32 USB: 5V (from computer/Wokwi)
- Onboard regulator: 3.3V for sensors

## Wokwi Simulation Notes
- Potentiometers simulate ACS712 current sensor and voltage divider
- Adjust pot1 for voltage (180V-260V range)
- Adjust pot2 for current (0A-15A range)
- Serial monitor shows JSON output every 3 seconds
- LCD shows rotating pages: Power, Cost, Temp, Alert
