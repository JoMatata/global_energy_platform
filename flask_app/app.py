from flask import Flask
from flask_app.routes.api_routes import api_bp
from flask_app.routes.dashboard_routes import dashboard_bp
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_app() -> Flask:
    app = Flask(__name__)

    # Register blueprints
    app.register_blueprint(api_bp,       url_prefix="/api")
    app.register_blueprint(dashboard_bp, url_prefix="")

    logger.info("Flask app created and routes registered")
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)