@echo off
echo 💳 Fraud Detection System - Web Application
echo ================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
echo Checking dependencies...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo ❌ Streamlit not found. Installing requirements...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install requirements
        pause
        exit /b 1
    )
)

REM Launch the application
echo.
echo 🚀 Launching Fraud Detection System...
echo Opening browser at: http://localhost:8501
echo Press Ctrl+C to stop the application
echo ----------------------------------------
echo.

python -m streamlit run app.py --server.port 8501

echo.
echo 👋 Application stopped
pause
