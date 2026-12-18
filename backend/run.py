"""Application entry point for running the Flask development server.

Run from the project root using the backend virtual environment:
    .\\backend\\venv\\Scripts\\python.exe .\\backend\\run.py
"""

import os
from app import create_app

# Create the Flask application instance using our app factory
app = create_app()

if __name__ == "__main__":
    # Read host, port, and debug mode from environment variables with safe dev defaults
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"

    app.run(host=host, port=port, debug=debug)
