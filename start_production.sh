#!/bin/bash

# Production Startup Script for Hostel Management System
# Usage: ./start_production.sh

echo "======================================"
echo "Starting Hostel Management System"
echo "======================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found!"
    echo "Please create one with: python -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "WARNING: .env file not found!"
    echo "Copying .env.example to .env"
    cp .env.example .env
    echo "Please edit .env with your configuration"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Set production environment
export FLASK_ENV=production

# Run pre-deployment checks
echo ""
echo "Running pre-deployment checks..."
python pre_deployment_check.py

if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Pre-deployment checks failed!"
    echo "Please fix the issues before starting production."
    read -p "Do you want to continue anyway? (yes/no): " continue
    if [ "$continue" != "yes" ]; then
        exit 1
    fi
fi

# Run database migrations
echo ""
echo "Running database migrations..."
flask db upgrade

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p instance/uploads
mkdir -p instance/backups
mkdir -p logs

# Start the application
echo ""
echo "Starting application with Gunicorn..."
echo "URL: http://0.0.0.0:8000"
echo "Press CTRL+C to stop"
echo ""

gunicorn -w 4 \
    -b 0.0.0.0:8000 \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log \
    --log-level info \
    "app:create_app('production')"
