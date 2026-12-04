#!/usr/bin/env bash
# Build script for Render.com deployment

set -o errexit  # Exit on error

echo "🔧 Starting build process..."

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Fix/Initialize database
echo "🗄️  Fixing database..."
python fix_database.py || echo "⚠️  Database fix encountered issues but continuing..."

# Fix roles display_name
echo "🔧 Fixing roles..."
python fix_roles_display_name.py || echo "⚠️  Roles fix skipped"

echo "✅ Build complete!"
