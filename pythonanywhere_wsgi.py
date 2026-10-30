"""
WSGI Configuration for PythonAnywhere

Copy this file content to your PythonAnywhere WSGI configuration file.
Replace 'YOURUSERNAME' with your actual PythonAnywhere username.
"""

import sys
import os
from dotenv import load_dotenv

# REPLACE 'YOURUSERNAME' WITH YOUR ACTUAL PYTHONANYWHERE USERNAME
project_home = '/home/YOURUSERNAME/hostelos'

# Add project directory to path
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Load environment variables from .env file
load_dotenv(os.path.join(project_home, '.env'))

# Import and create Flask application
from app import create_app
application = create_app('production')
