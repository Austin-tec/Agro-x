@echo off
REM Setup script for AgroX Backend (Windows)
REM Run this script to set up the Flask backend with all dependencies

echo AgroX Backend Setup
echo ===================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH. Please install Python first.
    pause
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Initialize database
echo Initializing database...
python -c "from app import create_app; app = create_app(); print('Database initialized successfully!')"

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo WARNING: Please update .env with your email configuration
)

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Update .env file with your email configuration
echo 2. Run: python app.py
echo 3. Flask server will start on http://localhost:5000
echo.
echo API Documentation:
echo - Register Waitlist: POST /api/waitlist/register
echo - Check Status:      GET /api/waitlist/check/^<email^>
echo - Waitlist Stats:    GET /api/waitlist/stats
echo - Register User:     POST /api/auth/register (after launch)
echo - Login:             POST /api/auth/login
echo.
pause
