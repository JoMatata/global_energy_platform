from flask import Blueprint, render_template
from app.services.reporting import get_latest_prices, get_pipeline_report
from app.utils.logger import get_logger

logger = get_logger(__name__)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/", methods=["GET"])
def dashboard():
    """Renders the main dashboard page."""
    try:
        prices = get_latest_prices()
        report = get_pipeline_report()
        return render_template(
            "dashboard.html",
            prices=prices,
            report=report,
        )
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        return f"<h1>Error loading dashboard: {str(e)}</h1>", 500