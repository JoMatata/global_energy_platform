import requests
from datetime import datetime
from app.utils.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)

BASE_URL = "https://api.eia.gov/v2"

def fetch_electricity_prices(start: str = "2024-01", end: str = None) -> dict:
    """
    Fetches U.S. retail electricity prices by state from EIA.
    
    Args:
        start: Start period in YYYY-MM format
        end:   End period in YYYY-MM format (defaults to today)
    
    Returns:
        Raw API response as a dictionary
    """
    if end is None:
        end = datetime.today().strftime("%Y-%m")

    url = f"{BASE_URL}/electricity/retail-sales/data/"

    params = {
        "api_key": Config.EIA_API_KEY,
        "data[]": "price",
        "facets[sectorid][]": "RES",        # Residential sector
        "frequency": "monthly",
        "start": start,
        "end": end,
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "length": 500,
        "offset": 0,
    }

    logger.info(f"Fetching electricity prices from {start} to {end}")

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()  # raises error if status != 200

        data = response.json()
        record_count = len(data.get("response", {}).get("data", []))
        logger.info(f"Successfully fetched {record_count} electricity records")

        return data

    except requests.exceptions.Timeout:
        logger.error("EIA API request timed out")
        raise

    except requests.exceptions.HTTPError as e:
        logger.error(f"EIA API HTTP error: {e.response.status_code} - {e.response.text}")
        raise

    except requests.exceptions.RequestException as e:
        logger.error(f"EIA API request failed: {str(e)}")
        raise


def fetch_petroleum_prices(start: str = "2024-01", end: str = None) -> dict:
    """
    Fetches U.S. retail petroleum/gasoline prices from EIA.
    
    Args:
        start: Start period in YYYY-MM-DD format
        end:   End period in YYYY-MM-DD format (defaults to today)
    
    Returns:
        Raw API response as a dictionary
    """
    if end is None:
        end = datetime.today().strftime("%Y-%m-%d")

    url = f"{BASE_URL}/petroleum/pri/gnd/data/"

    params = {
        "api_key": Config.EIA_API_KEY,
        "data[]": "value",
        "facets[product][]": "EPM0",        # Regular gasoline
        "facets[duoarea][]": "NUS",          # National U.S. average
        "frequency": "weekly",
        "start": start,
        "end": end,
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "length": 500,
        "offset": 0,
    }

    logger.info(f"Fetching petroleum prices from {start} to {end}")

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()
        record_count = len(data.get("response", {}).get("data", []))
        logger.info(f"Successfully fetched {record_count} petroleum records")

        return data

    except requests.exceptions.Timeout:
        logger.error("EIA API request timed out")
        raise

    except requests.exceptions.HTTPError as e:
        logger.error(f"EIA API HTTP error: {e.response.status_code} - {e.response.text}")
        raise

    except requests.exceptions.RequestException as e:
        logger.error(f"EIA API request failed: {str(e)}")
        raise


def fetch_natural_gas_prices(start: str = "2024-01", end: str = None) -> dict:
    """
    Fetches U.S. natural gas prices from EIA.
    
    Args:
        start: Start period in YYYY-MM format
        end:   End period in YYYY-MM format (defaults to today)
    
    Returns:
        Raw API response as a dictionary
    """
    if end is None:
        end = datetime.today().strftime("%Y-%m")

    url = f"{BASE_URL}/natural-gas/pri/sum/data/"

    params = {
        "api_key": Config.EIA_API_KEY,
        "data[]": "value",
        "facets[process][]": "PRS",         # Residential price
        "frequency": "monthly",
        "start": start,
        "end": end,
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "length": 500,
        "offset": 0,
    }

    logger.info(f"Fetching natural gas prices from {start} to {end}")

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()
        record_count = len(data.get("response", {}).get("data", []))
        logger.info(f"Successfully fetched {record_count} natural gas records")

        return data

    except requests.exceptions.Timeout:
        logger.error("EIA API request timed out")
        raise

    except requests.exceptions.HTTPError as e:
        logger.error(f"EIA API HTTP error: {e.response.status_code} - {e.response.text}")
        raise

    except requests.exceptions.RequestException as e:
        logger.error(f"EIA API request failed: {str(e)}")
        raise