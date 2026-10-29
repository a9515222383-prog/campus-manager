#!/usr/bin/env bash
# Render build script

set -o errexit

echo "==> Installing dependencies..."
pip install -r requirements.txt

echo "==> Initializing database..."
python init_db.py

echo "==> Seeding database..."
python scripts/seed.py || echo "Seeding skipped (data may already exist)"

echo "==> Build completed successfully!"
