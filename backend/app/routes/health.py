"""Health check endpoint for verifying that the Flask API is up and running."""

from flask import Blueprint, jsonify

# Create a Blueprint for health-check routes, all prefixed with /api
health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Return a simple JSON status response for GET /api/health."""
    return jsonify(
        {
            "status": "success",
            "message": "Public Transport Tracking System API is running",
        }
    ), 200
