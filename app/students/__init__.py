from flask import Blueprint

students_bp = Blueprint("students", __name__, url_prefix="/students")

from . import routes

__all__ = ['students_bp']
