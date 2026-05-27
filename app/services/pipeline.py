import uuid
from datetime import datetime, timezone

from app.ingestion.api_client import (
    fetch_electricity_prices,
    fetch_petroleum_prices,
    fetch_natural_gas_prices,
)
from app.transformation.transformer import (
    transform_electricity_records,
    transform_petroleum_records,
    transform_natural_gas_records,
)
from app.validation.validator import validate_records
from app.loaders.mongo_loader import (
    save_raw_data,
    upsert_records,
    save_pipeline_run,
    save_quality_check,
)
from app.utils.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def run_pipeline(start: str = "2024-01", end: str = None) -> dict:
    """
    Runs the full end-to-end energy data pipeline.

    Steps:
        1. Generate batch ID for this run
        2. Fetch raw data from EIA for all three product types
        3. Save raw data to MongoDB (audit trail)
        4. Transform records into clean shape
        5. Validate transformed records
        6. Save quality check results to MongoDB
        7. Upsert valid records into curated collections
        8. Save pipeline run metadata to MongoDB

    Args:
        start: Start period e.g. "2024-01"
        end:   End period e.g. "2024-06" (defaults to today)

    Returns:
        Pipeline run summary dict
    """
    batch_id = str(uuid.uuid4())
    started_at = datetime.now(timezone.utc)

    logger.info(f"Pipeline started — batch_id: {batch_id}")

    # Track totals across all product types
    total_valid = 0
    total_invalid = 0
    total_upserted = 0
    pipeline_status = "success"
    errors = []

    # ------------------------------------------------------------------ #
    # Product config — each entry drives the same pipeline steps below    #
    # ------------------------------------------------------------------ #
    products = [
        {
            "name":       "electricity",
            "fetcher":    lambda: fetch_electricity_prices(start=start, end=end),
            "transformer": transform_electricity_records,
            "collection": Config.ELECTRICITY_COLLECTION,
        },
        {
            "name":       "petroleum",
            "fetcher":    lambda: fetch_petroleum_prices(
                              start=f"{start}-01" if len(start) == 7 else start,
                              end=f"{end}-01" if end and len(end) == 7 else end
                          ),
            "transformer": transform_petroleum_records,
            "collection": Config.FUEL_COLLECTION,
        },
        {
            "name":       "natural_gas",
            "fetcher":    lambda: fetch_natural_gas_prices(start=start, end=end),
            "transformer": transform_natural_gas_records,
            "collection": Config.NATURAL_GAS_COLLECTION,
        },
    ]

    for product in products:
        product_name = product["name"]
        logger.info(f"Processing product: {product_name}")

        try:
            # Step 1 — Fetch
            raw_data = product["fetcher"]()
            raw_records = raw_data.get("response", {}).get("data", [])

            if not raw_records:
                logger.warning(f"No records returned for {product_name} — skipping")
                continue

            # Step 2 — Save raw to MongoDB
            save_raw_data(raw_data, product_type=product_name, batch_id=batch_id)

            # Step 3 — Transform
            transformed = product["transformer"](raw_records, batch_id)

            # Step 4 — Validate
            validation_result = validate_records(transformed, batch_id)
            quality_report = validation_result["quality_report"]
            valid_records = validation_result["valid_records"]

            # Step 5 — Save quality check to MongoDB
            save_quality_check(quality_report)

            # Step 6 — Upsert valid records into curated collection
            if valid_records:
                upsert_summary = upsert_records(valid_records, product["collection"])
                total_upserted += upsert_summary.get("upserted", 0)

            total_valid += quality_report["valid_count"]
            total_invalid += quality_report["invalid_count"]

        except Exception as e:
            pipeline_status = "partial_failure"
            error_msg = f"{product_name} failed: {str(e)}"
            errors.append(error_msg)
            logger.error(error_msg)
            # Continue to next product — don't let one failure kill the whole run
            continue

    # ------------------------------------------------------------------ #
    # Save pipeline run metadata                                           #
    # ------------------------------------------------------------------ #
    finished_at = datetime.now(timezone.utc)
    duration_seconds = (finished_at - started_at).total_seconds()

    run_metadata = {
        "batch_id":         batch_id,
        "status":           pipeline_status,
        "start_period":     start,
        "end_period":       end,
        "started_at":       started_at,
        "finished_at":      finished_at,
        "duration_seconds": duration_seconds,
        "total_valid":      total_valid,
        "total_invalid":    total_invalid,
        "total_upserted":   total_upserted,
        "errors":           errors,
    }

    save_pipeline_run(run_metadata)

    logger.info(
        f"Pipeline finished — "
        f"status: {pipeline_status} | "
        f"valid: {total_valid} | "
        f"invalid: {total_invalid} | "
        f"upserted: {total_upserted} | "
        f"duration: {duration_seconds:.1f}s"
    )

    return run_metadata