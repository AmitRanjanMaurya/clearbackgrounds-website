#!/usr/bin/python3
"""
Passenger WSGI file for Hostliger cPanel Python deployment
This file is required for Python applications on shared hosting
"""
import sys
import os

# Add your project directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Import your FastAPI application
from app import app as application

# This is what Passenger will call
if __name__ == "__main__":
    application.run()
