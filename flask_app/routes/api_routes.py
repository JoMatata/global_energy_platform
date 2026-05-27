from flask import Blueprint, jsonify
from app.services.reporting import get_latest_prices, get_pipeline_report
from app.utils.logger import get_logger

logger = get_logger(__name__)

api_bp = Blueprint("api", __name__)


@api_bp.route("/prices", methods=["GET"])
def prices():
    """Returns latest curated prices for all product types."""
    try:
        data = get_latest_prices()
        return jsonify({
            "status": "ok",
            "as_of":  __import__("datetime").datetime.utcnow().isoformat(),
            "data":   data,
        })
    except Exception as e:
        logger.error(f"Error fetching prices: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500


@api_bp.route("/report", methods=["GET"])
def report():
    """Returns latest pipeline run summary and quality check results."""
    try:
        data = get_pipeline_report()
        return jsonify({"status": "ok", "data": data})
    except Exception as e:
        logger.error(f"Error fetching report: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500