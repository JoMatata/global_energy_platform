from datetime import datetime, timezone
from app.utils.logger import get_logger

logger = get_logger(__name__)


def transform_electricity_records(
    raw_records: list[dict],
    batch_id: str
) -> list[dict]:
    """
    Transforms raw EIA electricity records into a clean, consistent shape.

    Args:
        raw_records: List of raw records from the API response
        batch_id:    Pipeline run identifier for traceability

    Returns:
        List of cleaned records ready for MongoDB curated collection
    """
    transformed = []
    skipped = 0

    for record in raw_records:
        try:
            transformed.append({
                "period":              record["period"],
                "area_id":             record.get("stateid", "UNKNOWN"),
                "area_name":           record.get("stateDescription", "Unknown"),
                "sector_id":           record.get("sectorid", ""),
                "sector_name":         record.get("sectorName", ""),
                "product_type":        "electricity",
                "price":               float(record["price"]),
                "currency":            "USD",
                "unit":                record.get("price-units", "cents per kilowatt-hour"),
                "source":              "EIA_API_v2",
                "series":              record.get("series", ""),
                "ingestion_timestamp": datetime.now(timezone.utc),
                "batch_id":            batch_id,
            })
        except (ValueError, KeyError) as e:
            skipped += 1
            logger.warning(f"Skipped electricity record due to error: {e} | record: {record}")

    logger.info(
        f"Electricity transformation complete — "
        f"transformed: {len(transformed)} | skipped: {skipped}"
    )
    return transformed


def transform_petroleum_records(
    raw_records: list[dict],
    batch_id: str
) -> list[dict]:
    """
    Transforms raw EIA petroleum records into a clean, consistent shape.
    """
    transformed = []
    skipped = 0

    for record in raw_records:
        try:
            transformed.append({
                "period":              record["period"],
                "area_id":             record.get("duoarea", "UNKNOWN"),
                "area_name":           record.get("area-name", "Unknown"),
                "product_type":        "petroleum",
                "product_name":        record.get("product-name", ""),
                "process_name":        record.get("process-name", ""),
                "price":               float(record["value"]),
                "currency":            "USD",
                "unit":                record.get("units", "$/GAL"),
                "source":              "EIA_API_v2",
                "series":              record.get("series", ""),
                "ingestion_timestamp": datetime.now(timezone.utc),
                "batch_id":            batch_id,
            })
        except (ValueError, KeyError) as e:
            skipped += 1
            logger.warning(f"Skipped petroleum record due to error: {e} | record: {record}")

    logger.info(
        f"Petroleum transformation complete — "
        f"transformed: {len(transformed)} | skipped: {skipped}"
    )
    return transformed


def transform_natural_gas_records(
    raw_records: list[dict],
    batch_id: str
) -> list[dict]:
    """
    Transforms raw EIA natural gas records into a clean, consistent shape.
    """
    transformed = []
    skipped = 0

    for record in raw_records:
        try:
            transformed.append({
                "period":              record["period"],
                "area_id":             record.get("duoarea", "UNKNOWN"),
                "area_name":           record.get("area-name", "Unknown"),
                "product_type":        "natural_gas",
                "product_name":        record.get("product-name", ""),
                "process_name":        record.get("process-name", ""),
                "price":               float(record["value"]),
                "currency":            "USD",
                "unit":                record.get("units", "$/MCF"),
                "source":              "EIA_API_v2",
                "series":              record.get("series", ""),
                "ingestion_timestamp": datetime.now(timezone.utc),
                "batch_id":            batch_id,
            })
        except (ValueError, KeyError) as e:
            skipped += 1
            logger.warning(f"Skipped natural gas record due to error: {e} | record: {record}")

    logger.info(
        f"Natural gas transformation complete — "
        f"transformed: {len(transformed)} | skipped: {skipped}"
    )
    return transformed