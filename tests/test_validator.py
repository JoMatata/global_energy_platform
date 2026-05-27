import pytest
from app.validation.validator import validate_records

BATCH_ID = "test-batch-002"

def make_record(**overrides):
    base = {
        "period":       "2024-01",
        "area_id":      "CA",
        "product_type": "electricity",
        "price":        25.0,
        "currency":     "USD",
        "unit":         "cents per kilowatt-hour",
        "source":       "EIA_API_v2",
        "series":       "test-series",
    }
    base.update(overrides)
    return base


class TestValidator:

    def test_valid_records_pass(self):
        records = [make_record(), make_record(area_id="TX", series="tx-series")]
        result = validate_records(records, BATCH_ID)
        assert result["quality_report"]["valid_count"] == 2
        assert result["quality_report"]["invalid_count"] == 0
        assert result["quality_report"]["passed"] is True

    def test_negative_price_caught(self):
        records = [make_record(price=-5.0)]
        result = validate_records(records, BATCH_ID)
        assert result["quality_report"]["invalid_count"] == 1
        assert result["quality_report"]["check_breakdown"]["negative_price_errors"] == 1

    def test_null_required_field_caught(self):
        records = [make_record(area_id=None)]
        result = validate_records(records, BATCH_ID)
        assert result["quality_report"]["invalid_count"] == 1
        assert result["quality_report"]["check_breakdown"]["null_errors"] == 1

    def test_wrong_price_type_caught(self):
        records = [make_record(price="not_a_number")]
        result = validate_records(records, BATCH_ID)
        assert result["quality_report"]["invalid_count"] == 1
        assert result["quality_report"]["check_breakdown"]["type_errors"] == 1

    def test_duplicate_records_caught(self):
        record = make_record()
        records = [record, record.copy()]
        result = validate_records(records, BATCH_ID)
        assert result["quality_report"]["check_breakdown"]["duplicate_errors"] == 1

    def test_valid_records_returned_separately(self):
        records = [make_record(), make_record(price=-1.0)]
        result = validate_records(records, BATCH_ID)
        assert len(result["valid_records"]) == 1