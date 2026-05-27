from datetime import datetime, timezone
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Fields that must exist and must not be null in every record
REQUIRED_FIELDS = ["period", "area_id", "product_type", "price", "currency", "unit", "source"]


def validate_records(records: list[dict], batch_id: str) -> dict:
    """
    Runs all data quality checks on a list of transformed records.
    
    Checks performed:
        1. Null / missing required fields
        2. Price is a valid number
        3. Price is not negative
        4. Period is a non-empty string
        5. Duplicate detection by business key

    Args:
        records:  List of transformed records
        batch_id: Pipeline run identifier

    Returns:
        Structured quality report with valid records and full audit trail
    """
    valid_records = []
    invalid_records = []

    # Track seen business keys for duplicate detection
    seen_keys = set()

    # Check-level counters
    null_errors = 0
    type_errors = 0
    negative_price_errors = 0
    duplicate_errors = 0

    for record in records:
        errors = []

        # Check 1 — Null / missing required fields
        for field in REQUIRED_FIELDS:
            if field not in record or record[field] is None or record[field] == "":
                errors.append(f"null_or_missing: {field}")
                null_errors += 1

        # Check 2 — Price must be a number
        price = record.get("price")
        if not isinstance(price, (int, float)):
            errors.append(f"type_error: price is {type(price).__name__}, expected float")
            type_errors += 1

        # Check 3 — Price must not be negative
        elif price < 0:
            errors.append(f"negative_price: {price}")
            negative_price_errors += 1

        # Check 4 — Period must be a non-empty string
        period = record.get("period", "")
        if not isinstance(period, str) or not period.strip():
            errors.append("invalid_period: empty or non-string")

        # Check 5 — Duplicate detection
        business_key = (
            record.get("period", ""),
            record.get("area_id", ""),
            record.get("product_type", ""),
            record.get("series", ""),
        )
        if business_key in seen_keys:
            errors.append(f"duplicate: {business_key}")
            duplicate_errors += 1
        else:
            seen_keys.add(business_key)

        # Route to valid or invalid bucket
        if errors:
            invalid_records.append({
                "record": record,
                "errors": errors
            })
        else:
            valid_records.append(record)

    # Build structured quality report
    quality_report = {
        "batch_id":         batch_id,
        "product_type":     records[0]["product_type"] if records else "unknown",
        "checked_at":       datetime.now(timezone.utc),
        "total_records":    len(records),
        "valid_count":      len(valid_records),
        "invalid_count":    len(invalid_records),
        "check_breakdown": {
            "null_errors":           null_errors,
            "type_errors":           type_errors,
            "negative_price_errors": negative_price_errors,
            "duplicate_errors":      duplicate_errors,
        },
        "sample_failures":  invalid_records[:5],  # store first 5 failing records
        "passed":           len(invalid_records) == 0,
    }

    logger.info(
        f"Validation complete [{quality_report['product_type']}] — "
        f"valid: {quality_report['valid_count']} | "
        f"invalid: {quality_report['invalid_count']} | "
        f"passed: {quality_report['passed']}"
    )

    if invalid_records:
        logger.warning(
            f"Validation failures detected — "
            f"nulls: {null_errors} | "
            f"type errors: {type_errors} | "
            f"negative prices: {negative_price_errors} | "
            f"duplicates: {duplicate_errors}"
        )

    return {
        "valid_records":  valid_records,
        "quality_report": quality_report,
    }
    