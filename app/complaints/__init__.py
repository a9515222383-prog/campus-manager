"""Complaints management blueprint."""
from flask import Blueprint

complaints_bp = Blueprint("complaints", __name__)

from app.complaints import routes  # noqa: E402, F401
