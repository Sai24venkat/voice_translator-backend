from flask import Blueprint

# Create blueprints
health_bp = Blueprint('health', __name__)
translation_bp = Blueprint('translation', __name__)

# Import routes
from app.routes import health, translation
