from app.utils.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)

if __name__ == "__main__":
    Config.validate()
    logger.info(f"Database: {Config.DATABASE_NAME}")
    logger.info(f"EIA Key loaded: {'Yes' if Config.EIA_API_KEY else 'No'}")
    logger.info(f"MongoDB URI loaded: {'Yes' if Config.MONGODB_URI else 'No'}")