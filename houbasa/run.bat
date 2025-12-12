@echo off
REM Windows batch script to run the Semantic Topic Mapping System

echo ======================================================================
echo Semantic Topic Mapping System - Launcher
echo ======================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Please create .env file and add your GEMINI_API_KEY
    echo.
    echo You can copy .env.example to .env and edit it:
    echo   copy .env.example .env
    echo.
    pause
    exit /b 1
)

REM Check if dependencies are installed
echo Checking dependencies...
python -c "import google.generativeai" >nul 2>&1
if errorlevel 1 (
    echo Dependencies not installed. Installing now...
    python -m pip install -r requirements.txt
    echo.
)

REM Run the main program
echo Starting Semantic Topic Mapping System...
echo.
python main.py

echo.
echo ======================================================================
echo Process complete!
echo ======================================================================
pause
