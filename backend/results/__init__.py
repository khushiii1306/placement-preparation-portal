
from flask import Blueprint

results_bp = Blueprint(
    "results",
    __name__,
    url_prefix="/api/results"
)

from . import routes
