#!/usr/bin/env bash
# Render build script

set -o errexit

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Initializing database..."
# For first deployment, create all tables directly
python -c "from app import create_app; from app.extensions import db; app = create_app('production'); app.app_context().push(); db.create_all(); print('Database tables created')"

echo "Seeding database..."
python scripts/seed.py || echo "Seeding failed or already complete"
