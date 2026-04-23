#!/bin/bash
echo ""
echo " ================================"
echo "  CyberSec AI Assistant Launcher"
echo " ================================"
echo ""

# Go to script's directory
cd "$(dirname "$0")"

# Create venv if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[1/4] Creating virtual environment..."
    python3 -m venv venv
else
    echo "[1/4] Virtual environment found!"
fi

# Activate venv
echo "[2/4] Activating virtual environment..."
source venv/bin/activate

# Install requirements if needed
echo "[3/4] Checking dependencies..."
pip install -q -r requirements.txt

# Check if Ollama is running
echo "[4/4] Checking Ollama..."
if ! curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo " Ollama not running. Starting it..."
    ollama serve &
    sleep 3
else
    echo " Ollama already running!"
fi

echo ""
echo " Opening at http://localhost:8501"
echo " Press Ctrl+C to stop"
echo ""
streamlit run app.py