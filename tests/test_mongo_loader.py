import uuid
from app.ingestion.api_client import fetch_electricity_prices
from app.loaders.mongo_loader import save_raw_data, get_db
from app.utils.logger import get_logger

logger = get_logger(__name__)

if __name__ == "__main__":

    # Generate a unique batch ID for this run
    batch_id = str(uuid.uuid4())
    logger.info(f"Test batch ID: {batch_id}")

    # Fetch real data
    raw = fetch_electricity_prices(start="2024-01", end="2024-02")

    # Save raw to MongoDB
    doc_id = save_raw_data(raw, product_type="electricity", batch_id=batch_id)
    logger.info(f"Raw document saved with ID: {doc_id}")

    # Confirm it's actually in MongoDB
    db = get_db()
    saved = db["raw_api_data"].find_one({"batch_id": batch_id})
    logger.info(f"Confirmed in MongoDB — batch_id: {saved['batch_id']}")
    logger.info(f"Product type: {saved['product_type']}")
    logger.info(f"Ingestion timestamp: {saved['ingestion_timestamp']}")