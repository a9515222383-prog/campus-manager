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

# Initialize database (will check if already initialized)
echo "🗄️  Initializing database..."
python init_db.py || echo "⚠️  Database initialization skipped (already exists)"

echo "✅ Build complete!"
