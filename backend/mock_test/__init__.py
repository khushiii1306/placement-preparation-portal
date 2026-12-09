
from flask import Blueprint

mock_test_bp = Blueprint(
    "mock_test",
    __name__,
    url_prefix="/api/mock-tests"
)

from . import routes
