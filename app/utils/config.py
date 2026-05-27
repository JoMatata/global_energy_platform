import os
from dotenv import load_dotenv
from app.utils.logger import get_logger

load_dotenv()

logger = get_logger(__name__)

class Config:
    """
    Central configuration object.
    Loads all environment variables and validates required ones exist.
    """

    MONGODB_URI: str = os.getenv("MONGODB_URI", "")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "energy_platform")
    EIA_API_KEY: str = os.getenv("EIA_API_KEY", "")
    AIRFLOW_HOME: str = os.getenv("AIRFLOW_HOME", "./airflow")

    # MongoDB collection names — single source of truth
    RAW_COLLECTION: str = "raw_api_data"
    FUEL_COLLECTION: str = "fuel_prices"
    ELECTRICITY_COLLECTION: str = "electricity_prices"
    NATURAL_GAS_COLLECTION: str = "natural_gas_prices"
    PIPELINE_RUNS_COLLECTION: str = "pipeline_runs"
    QUALITY_CHECKS_COLLECTION: str = "data_quality_checks"

    @classmethod
    def validate(cls) -> None:
        """
        Call this at startup to catch missing credentials early.
        Fails loudly instead of silently breaking later.
        """
        required = {
            "MONGODB_URI": cls.MONGODB_URI,
            "EIA_API_KEY": cls.EIA_API_KEY,
        }

        missing = [key for key, value in required.items() if not value]

        if missing:
            logger.error(f"Missing required environment variables: {missing}")
            raise EnvironmentError(
                f"Missing required environment variables: {missing}"
            )

        logger.info("Configuration validated successfully")