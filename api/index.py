"""
Vercel serverless entry point.
Adds the backend package to the Python path and exposes the FastAPI app
so Vercel can route /api/* requests to it.
"""
import sys
import os

# Add the backend directory to Python path so `from app.* import …` works
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.main import app  # noqa: E402, F401 — re-exported for Vercel
