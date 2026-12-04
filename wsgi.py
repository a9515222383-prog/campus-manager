"""
WSGI entry point for production deployment
"""
import os
import sys

# Ensure app is importable
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app

# Create app instance with production config
try:
    app = create_app('production')
    print("✅ Flask app created successfully")
except Exception as e:
    print(f"❌ Error creating Flask app: {e}")
    import traceback
    traceback.print_exc()
    raise

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
