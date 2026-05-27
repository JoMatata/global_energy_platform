from app.services.pipeline import run_pipeline
from app.utils.logger import get_logger

logger = get_logger(__name__)

if __name__ == "__main__":
    result = run_pipeline(start="2024-01", end="2024-03")

    logger.info("=== PIPELINE RUN SUMMARY ===")
    logger.info(f"Batch ID:         {result['batch_id']}")
    logger.info(f"Status:           {result['status']}")
    logger.info(f"Total valid:      {result['total_valid']}")
    logger.info(f"Total invalid:    {result['total_invalid']}")
    logger.info(f"Total upserted:   {result['total_upserted']}")
    logger.info(f"Duration:         {result['duration_seconds']:.1f}s")
    logger.info(f"Errors:           {result['errors']}")