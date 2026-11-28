# Vercel serverless function entry point
import os
import sys

# Add the parent directory to path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app

# Create the Flask app
app = create_app('production')

# Vercel serverless handler
def handler(request):
    return app(request.environ, request.start_response)
