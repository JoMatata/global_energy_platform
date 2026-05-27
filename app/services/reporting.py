from datetime import datetime, timezone, timedelta
from app.loaders.mongo_loader import get_db
from app.utils.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_latest_prices() -> dict:
    """
    Returns the most recent price record per area and product type.
    """
    db = get_db()
    results = {}

    collections = {
        "electricity": Config.ELECTRICITY_COLLECTION,
        "petroleum":   Config.FUEL_COLLECTION,
        "natural_gas": Config.NATURAL_GAS_COLLECTION,
    }

    for product_type, collection_name in collections.items():
        collection = db[collection_name]

        # Get latest period available
        latest = collection.find_one(
            {}, sort=[("period", -1)]
        )

        if not latest:
            results[product_type] = []
            continue

        latest_period = latest["period"]

        # Get all records for that latest period
        records = list(collection.find(
            {"period": latest_period},
            {"_id": 0}  # exclude MongoDB internal ID from response
        ))

        # Convert datetime objects to strings for JSON serialisation
        for record in records:
            if "ingestion_timestamp" in record:
                record["ingestion_timestamp"] = record["ingestion_timestamp"].isoformat()

        results[product_type] = records
        logger.info(f"Latest {product_type} prices — period: {latest_period} | records: {len(records)}")

    return results


def get_pipeline_report() -> dict:
    """
    Returns the latest pipeline run summary and quality check results.
    """
    db = get_db()

    # Latest pipeline run
    latest_run = db[Config.PIPELINE_RUNS_COLLECTION].find_one(
        {}, sort=[("started_at", -1)],
        projection={"_id": 0}
    )

    if not latest_run:
        return {"error": "No pipeline runs found"}

    # Convert datetimes to strings
    for field in ["started_at", "finished_at", "created_at"]:
        if field in latest_run and isinstance(latest_run[field], datetime):
            latest_run[field] = latest_run[field].isoformat()

    # Quality checks from the same batch
    batch_id = latest_run.get("batch_id")
    quality_checks = list(db[Config.QUALITY_CHECKS_COLLECTION].find(
        {"batch_id": batch_id},
        {"_id": 0}
    ))

    # Convert datetimes in quality checks
    for check in quality_checks:
        for field in ["checked_at", "created_at"]:
            if field in check and isinstance(check[field], datetime):
                check[field] = check[field].isoformat()

    return {
        "latest_run":     latest_run,
        "quality_checks": quality_checks,
    }