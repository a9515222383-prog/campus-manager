#!/usr/bin/env bash
# Render build script

set -o errexit

pip install -r requirements.txt

# Run migrations
flask db upgrade

# Seed database (only if tables are empty)
python scripts/seed.py
