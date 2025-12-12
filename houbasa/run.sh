#!/bin/bash
# Unix/Linux/Mac shell script to run the Semantic Topic Mapping System

echo "======================================================================"
echo "Semantic Topic Mapping System - Launcher"
echo "======================================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "WARNING: .env file not found!"
    echo "Please create .env file and add your GEMINI_API_KEY"
    echo ""
    echo "You can copy .env.example to .env and edit it:"
    echo "  cp .env.example .env"
    echo ""
    exit 1
fi

# Check if dependencies are installed
echo "Checking dependencies..."
python3 -c "import google.generativeai" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Dependencies not installed. Installing now..."
    python3 -m pip install -r requirements.txt
    echo ""
fi

# Run the main program
echo "Starting Semantic Topic Mapping System..."
echo ""
python3 main.py

echo ""
echo "======================================================================"
echo "Process complete!"
echo "======================================================================"
