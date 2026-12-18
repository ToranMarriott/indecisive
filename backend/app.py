import os
from pathlib import Path

from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from routes.health import health_bp
from routes.recommendations import recommendations_bp
from routes.recipes import recipes_bp

def create_app():
    # Load settings from backend .env to environment variables
    load_dotenv(Path(__file__).parent / ".env")

    app = Flask(__name__)

    # Allow the frontend to call API routes
    CORS(
        app, resources={
            r"/api/*": {
                "origins": os.getenv("FRONTEND_ORIGIN", "http://localhost:5173") # Default
            }
        }
    )

    # Register health route under /api
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(recommendations_bp, url_prefix="/api")
    app.register_blueprint(recipes_bp, url_prefix="/api")

    return app

if __name__ == "__main__":
    create_app().run(debug=True)
