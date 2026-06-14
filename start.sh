#!/bin/bash
# ⚡ VOLTIX AI - Quick Launch Script

echo "╔══════════════════════════════════════════════╗"
echo "║        ⚡ VOLTIX AI LAUNCHER                ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi

echo "✅ Python found"

# Create data directory
mkdir -p data

# Start Python simulation in background
echo "🚀 Starting Python Simulation Engine..."
python3 python_simulation/simulator.py &
SIM_PID=$!

sleep 2

# Start HTTP server for dashboard
echo "🌐 Starting Dashboard Server on http://localhost:8080"
cd dashboard && python3 -m http.server 8080 &
WEB_PID=$!

echo ""
echo "✨ VOLTIX AI is running!"
echo "   📊 Dashboard: http://localhost:8080"
echo "   📁 Data File: data/energy_data.json"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for interrupt
trap "kill $SIM_PID $WEB_PID 2>/dev/null; echo ''; echo '👋 Voltix AI stopped.'; exit 0" INT
wait
