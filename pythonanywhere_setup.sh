#!/bin/bash
# Quick setup script for PythonAnywhere

echo "=================================================="
echo "PythonAnywhere Setup Script"
echo "=================================================="

# Check if we're in the right directory
if [ ! -f "wsgi.py" ]; then
    echo "ERROR: Run this from the campus-manager directory!"
    exit 1
fi

echo ""
echo "Step 1: Creating virtual environment..."
mkvirtualenv --python=/usr/bin/python3.10 campus-env

echo ""
echo "Step 2: Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Step 3: Setting up environment..."
echo "Please enter your PythonAnywhere username:"
read USERNAME

echo "Please enter your MySQL password:"
read -s MYSQL_PASSWORD

export DATABASE_URL="mysql://$USERNAME:$MYSQL_PASSWORD@$USERNAME.mysql.pythonanywhere-services.com/$USERNAME\$campusmanager"
export FLASK_ENV="production"
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"

echo ""
echo "Step 4: Initializing database..."
python fix_database.py

echo ""
echo "=================================================="
echo "Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Go to Web tab in PythonAnywhere dashboard"
echo "2. Add a new web app (Manual configuration, Python 3.10)"
echo "3. Configure WSGI file (see PYTHONANYWHERE_DEPLOY.md)"
echo "4. Set virtualenv to: /home/$USERNAME/.virtualenvs/campus-env"
echo "5. Set static files: /static/ -> /home/$USERNAME/campus-manager/app/static"
echo "6. Click Reload"
echo ""
echo "Your app will be at: https://$USERNAME.pythonanywhere.com"
echo ""
