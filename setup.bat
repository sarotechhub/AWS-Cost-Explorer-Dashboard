@echo off
REM Setup script for AWS Cost Explorer Dashboard on Windows

echo.
echo ========================================
echo  AWS Cost Explorer Dashboard Setup
echo ========================================
echo.

REM Check Python version
echo Checking Python version...
python --version

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo   Setup complete!
echo ========================================
echo.
echo Next steps:
echo 1. Configure AWS credentials: aws configure
echo 2. Copy .env.example to .env and update budget settings
echo 3. Run: streamlit run app.py
echo.
pause
