"""Mess management blueprint."""
from flask import Blueprint

mess_bp = Blueprint("mess", __name__)

from app.mess import routes  # noqa: E402, F401
