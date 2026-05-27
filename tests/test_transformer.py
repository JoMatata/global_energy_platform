import pytest
from app.transformation.transformer import (
    transform_electricity_records,
    transform_petroleum_records,
    transform_natural_gas_records,
)

BATCH_ID = "test-batch-001"


class TestElectricityTransformer:

    def test_transforms_valid_record(self):
        raw = [{
            "period": "2024-01",
            "stateid": "CA",
            "stateDescription": "California",
            "sectorid": "RES",
            "sectorName": "residential",
            "price": "25.00",
            "price-units": "cents per kilowatt-hour",
        }]
        result = transform_electricity_records(raw, BATCH_ID)
        assert len(result) == 1
        assert result[0]["price"] == 25.0
        assert result[0]["product_type"] == "electricity"
        assert result[0]["area_id"] == "CA"
        assert result[0]["currency"] == "USD"

    def test_price_converted_to_float(self):
        raw = [{"period": "2024-01", "stateid": "TX", "stateDescription": "Texas",
                "sectorid": "RES", "sectorName": "residential",
                "price": "18.50", "price-units": "cents per kilowatt-hour"}]
        result = transform_electricity_records(raw, BATCH_ID)
        assert isinstance(result[0]["price"], float)

    def test_skips_record_with_missing_price(self):
        raw = [{"period": "2024-01", "stateid": "TX", "stateDescription": "Texas",
                "sectorid": "RES", "sectorName": "residential",
                "price-units": "cents per kilowatt-hour"}]
        result = transform_electricity_records(raw, BATCH_ID)
        assert len(result) == 0

    def test_batch_id_attached(self):
        raw = [{"period": "2024-01", "stateid": "NY", "stateDescription": "New York",
                "sectorid": "RES", "sectorName": "residential",
                "price": "20.00", "price-units": "cents per kilowatt-hour"}]
        result = transform_electricity_records(raw, BATCH_ID)
        assert result[0]["batch_id"] == BATCH_ID


class TestPetroleumTransformer:

    def test_transforms_valid_record(self):
        raw = [{
            "period": "2024-01-01",
            "duoarea": "NUS",
            "area-name": "U.S.",
            "product-name": "Total Gasoline",
            "process-name": "Retail Sales",
            "value": "3.50",
            "units": "$/GAL",
            "series": "EMM_EPM0_PTE_NUS_DPG",
        }]
        result = transform_petroleum_records(raw, BATCH_ID)
        assert len(result) == 1
        assert result[0]["price"] == 3.50
        assert result[0]["product_type"] == "petroleum"

    def test_price_is_float(self):
        raw = [{"period": "2024-01-01", "duoarea": "NUS", "area-name": "U.S.",
                "product-name": "Gasoline", "process-name": "Retail",
                "value": "3.698", "units": "$/GAL", "series": "test"}]
        result = transform_petroleum_records(raw, BATCH_ID)
        assert isinstance(result[0]["price"], float)


class TestNaturalGasTransformer:

    def test_transforms_valid_record(self):
        raw = [{
            "period": "2024-01",
            "duoarea": "SAR",
            "area-name": "USA-AR",
            "product-name": "Natural Gas",
            "process-name": "Price Delivered to Residential Consumers",
            "value": "20.05",
            "units": "$/MCF",
            "series": "N3010AR3",
        }]
        result = transform_natural_gas_records(raw, BATCH_ID)
        assert len(result) == 1
        assert result[0]["price"] == 20.05
        assert result[0]["product_type"] == "natural_gas"