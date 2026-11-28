#!/usr/bin/env bash
# exit on error
set -o errexit

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create instance directory if it doesn't exist
mkdir -p instance

# Initialize database
python << END
from app import create_app, db
from app.models import *

app = create_app('production')
with app.app_context():
    db.create_all()
    print('✅ Database tables created successfully!')
END

echo "✅ Build completed successfully!"
