@echo off
REM Production Startup Script for Hostel Management System (Windows)
REM Usage: start_production.bat

echo ======================================
echo Starting Hostel Management System
echo ======================================

REM Check if virtual environment exists
if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo Please create one with: python -m venv venv
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if .env file exists
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Copying .env.example to .env
    copy .env.example .env
    echo Please edit .env with your configuration
    pause
    exit /b 1
)

REM Set production environment
set FLASK_ENV=production

REM Run pre-deployment checks
echo.
echo Running pre-deployment checks...
python pre_deployment_check.py

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Pre-deployment checks failed!
    echo Please fix the issues before starting production.
    set /p continue="Do you want to continue anyway? (yes/no): "
    if not "%continue%"=="yes" exit /b 1
)

REM Run database migrations
echo.
echo Running database migrations...
flask db upgrade

REM Create necessary directories
echo Creating necessary directories...
if not exist "instance\uploads" mkdir instance\uploads
if not exist "instance\backups" mkdir instance\backups
if not exist "logs" mkdir logs

REM Start the application
echo.
echo Starting application...
echo URL: http://localhost:8000
echo Press CTRL+C to stop
echo.

python -m gunicorn -w 4 -b 0.0.0.0:8000 --access-logfile logs/access.log --error-logfile logs/error.log --log-level info "app:create_app('production')"

pause
