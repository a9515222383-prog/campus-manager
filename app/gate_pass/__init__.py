from flask import Blueprint

gate_pass_bp = Blueprint("gate_pass", __name__, url_prefix="/gate-pass")

from . import routes
