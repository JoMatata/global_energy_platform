from datetime import datetime, timezone
from pymongo import MongoClient, UpdateOne
from pymongo.errors import BulkWriteError, ConnectionFailure
from app.utils.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_db():
    """
    Creates and returns a MongoDB database connection.
    Called fresh each time to avoid stale connections.
    """
    try:
        client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=5000)
        # Force connection check immediately
        client.admin.command("ping")
        logger.info("MongoDB connection established")
        return client[Config.DATABASE_NAME]
    except ConnectionFailure as e:
        logger.error(f"MongoDB connection failed: {str(e)}")
        raise


def save_raw_data(raw_payload: dict, product_type: str, batch_id: str) -> str:
    """
    Saves the untouched API response to raw_api_data collection.
    This is your audit trail — never modify raw data.

    Args:
        raw_payload:  The exact response from the API
        product_type: 'electricity', 'petroleum', or 'natural_gas'
        batch_id:     Unique ID for this pipeline run

    Returns:
        Inserted document ID as string
    """
    db = get_db()
    collection = db[Config.RAW_COLLECTION]

    document = {
        "batch_id": batch_id,
        "product_type": product_type,
        "ingestion_timestamp": datetime.now(timezone.utc),
        "payload": raw_payload,
        "source": "EIA_API_v2",
    }

    result = collection.insert_one(document)
    logger.info(f"Raw {product_type} data saved — document id: {result.inserted_id}")
    return str(result.inserted_id)


def upsert_records(records: list[dict], collection_name: str) -> dict:
    """
    Inserts or updates records in a curated collection.
    Uses upsert so rerunning the pipeline never creates duplicates.

    Args:
        records:         List of cleaned/transformed records
        collection_name: Target MongoDB collection

    Returns:
        Summary dict with counts of inserted and updated records
    """
    if not records:
        logger.warning(f"No records to upsert into {collection_name}")
        return {"upserted": 0, "modified": 0}

    db = get_db()
    collection = db[collection_name]

    operations = []
    for record in records:
        # Business key — this combination must be unique per record
        filter_key = {
            "period": record["period"],
            "area_id": record["area_id"],
            "product_type": record["product_type"],
            "series": record.get("series", ""),
        }
        operations.append(
            UpdateOne(filter_key, {"$set": record}, upsert=True)
        )

    try:
        result = collection.bulk_write(operations, ordered=False)
        summary = {
            "upserted": result.upserted_count,
            "modified": result.modified_count,
        }
        logger.info(
            f"Upserted {collection_name} — "
            f"new: {summary['upserted']} | updated: {summary['modified']}"
        )
        return summary

    except BulkWriteError as e:
        logger.error(f"Bulk write error in {collection_name}: {e.details}")
        raise


def save_pipeline_run(run_metadata: dict) -> str:
    """
    Records metadata about each pipeline execution.
    Used for auditing, monitoring, and the Flask dashboard.

    Args:
        run_metadata: Dict containing run details (batch_id, status, counts etc.)

    Returns:
        Inserted document ID as string
    """
    db = get_db()
    collection = db[Config.PIPELINE_RUNS_COLLECTION]

    run_metadata["created_at"] = datetime.now(timezone.utc)
    result = collection.insert_one(run_metadata)
    logger.info(f"Pipeline run saved — batch_id: {run_metadata.get('batch_id')}")
    return str(result.inserted_id)


def save_quality_check(quality_result: dict) -> str:
    """
    Stores data quality check results for auditability.

    Args:
        quality_result: Dict from the validation layer

    Returns:
        Inserted document ID as string
    """
    db = get_db()
    collection = db[Config.QUALITY_CHECKS_COLLECTION]

    quality_result["created_at"] = datetime.now(timezone.utc)
    result = collection.insert_one(quality_result)
    logger.info(f"Quality check saved — batch_id: {quality_result.get('batch_id')}")
    return str(result.inserted_id)