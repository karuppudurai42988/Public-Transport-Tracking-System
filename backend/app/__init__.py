"""Flask application factory for the Public Transport Tracking System.

This module creates and configures the Flask app instance and sets up
Cross-Origin Resource Sharing (CORS) so our separate frontend can talk
to this backend API during development.
"""

import os
from flask import Flask
from flask_cors import CORS
from app.routes.health import health_bp
from app.routes.routes_api import routes_bp
from app.routes.buses_api import buses_bp


def create_app(test_config: dict | None = None) -> Flask:
    """Create, configure, and return the Flask application instance."""
    app = Flask(__name__)

    # Keep JSON keys in the exact order we define them in Python dicts
    app.json.sort_keys = False

    # Allow tests to override configuration safely if needed
    if test_config is not None:
        app.config.from_mapping(test_config)

    # Configure CORS for our decoupled frontend (e.g., Live Server :5500 or http.server :8000).
    # In production, set CORS_ORIGINS to your exact frontend domain instead of "*".
    cors_origins = os.environ.get("CORS_ORIGINS", "*")
    if cors_origins != "*":
        cors_origins = [origin.strip() for origin in cors_origins.split(",") if origin.strip()]

    CORS(
        app,
        resources={r"/*": {"origins": cors_origins}},
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    # Register API route blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(routes_bp)
    app.register_blueprint(buses_bp)

    return app
