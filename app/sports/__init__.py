"""Sports management blueprint."""
from flask import Blueprint

sports_bp = Blueprint("sports", __name__)

from app.sports import routes  # noqa: E402, F401
