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

# Run database migrations
echo "🗄️ Running database migrations..."
flask db upgrade

# Create initial data (if script exists)
echo "👤 Creating initial data..."
if [ -f "create_initial_data.py" ]; then
    python create_initial_data.py || echo "⚠️ Initial data creation skipped or already exists"
fi

echo "✅ Build complete!"
