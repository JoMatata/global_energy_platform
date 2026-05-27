from app.ingestion.api_client import (
    fetch_electricity_prices,
    fetch_petroleum_prices,
    fetch_natural_gas_prices
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

if __name__ == "__main__":

    # Test electricity
    elec = fetch_electricity_prices(start="2024-01", end="2024-06")
    records = elec.get("response", {}).get("data", [])
    logger.info(f"Electricity sample record: {records[0] if records else 'No data'}")

    # Test petroleum
    petro = fetch_petroleum_prices(start="2024-01-01", end="2024-06-01")
    records = petro.get("response", {}).get("data", [])
    logger.info(f"Petroleum sample record: {records[0] if records else 'No data'}")

    # Test natural gas
    gas = fetch_natural_gas_prices(start="2024-01", end="2024-06")
    records = gas.get("response", {}).get("data", [])
    logger.info(f"Natural gas sample record: {records[0] if records else 'No data'}")