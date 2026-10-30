#!/bin/bash
# PythonAnywhere Quick Setup Script
# Run this in PythonAnywhere Bash console

echo "🐍 HostelOS PythonAnywhere Setup"
echo "================================"

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Not in hostelos directory!"
    echo "Run: cd ~/hostelos"
    exit 1
fi

echo "📦 Creating virtual environment..."
python3.10 -m venv venv

echo "✅ Activating virtual environment..."
source venv/bin/activate

echo "📥 Installing dependencies (this takes 3-5 minutes)..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Create MySQL database in PythonAnywhere Databases tab"
echo "2. Create .env file with DATABASE_URL"
echo "3. Run: python init_db.py"
echo "4. Run: python scripts/seed.py"
echo "5. Configure Web App with WSGI file"
echo ""
echo "See PYTHONANYWHERE_DEPLOY.md for detailed instructions"
