from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

# ------------------------------------------------------------------ #
# Default arguments applied to every task in the DAG                  #
# ------------------------------------------------------------------ #
default_args = {
    "owner":            "energy_platform",
    "depends_on_past":  False,
    "retries":          3,
    "retry_delay":      timedelta(minutes=5),
    "email_on_failure": False,
    "email_on_retry":   False,
}


# ------------------------------------------------------------------ #
# Task functions — each one is a single responsibility                 #
# ------------------------------------------------------------------ #

def task_ingest_and_validate(**context):
    """
    Fetches raw data from EIA API for all three product types,
    saves to raw MongoDB collection, transforms and validates records.
    Pushes results to XCom so the next task can use them.
    """
    import uuid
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
    from app.loaders.mongo_loader import save_raw_data, save_quality_check
    from app.utils.logger import get_logger

    logger = get_logger(__name__)

    # Use Airflow's logical date as the period
    logical_date = context["logical_date"]
    start = logical_date.strftime("%Y-%m")
    end   = logical_date.strftime("%Y-%m")

    batch_id = str(uuid.uuid4())
    logger.info(f"DAG run — batch_id: {batch_id} | period: {start}")

    products = [
        {
            "name":        "electricity",
            "raw_data":    fetch_electricity_prices(start=start, end=end),
            "transformer": transform_electricity_records,
        },
        {
            "name":        "petroleum",
            "raw_data":    fetch_petroleum_prices(
                               start=f"{start}-01",
                               end=f"{end}-28"
                           ),
            "transformer": transform_petroleum_records,
        },
        {
            "name":        "natural_gas",
            "raw_data":    fetch_natural_gas_prices(start=start, end=end),
            "transformer": transform_natural_gas_records,
        },
    ]

    all_valid_records = {}

    for product in products:
        name     = product["name"]
        raw_data = product["raw_data"]
        records  = raw_data.get("response", {}).get("data", [])

        if not records:
            logger.warning(f"No records for {name} — skipping")
            all_valid_records[name] = []
            continue

        # Save raw
        save_raw_data(raw_data, product_type=name, batch_id=batch_id)

        # Transform
        transformed = product["transformer"](records, batch_id)

        # Validate
        result         = validate_records(transformed, batch_id)
        quality_report = result["quality_report"]
        valid_records  = result["valid_records"]

        # Save quality check
        save_quality_check(quality_report)

        all_valid_records[name] = valid_records
        logger.info(f"{name} — valid: {len(valid_records)}")

    # Push to XCom so next task can load records
    context["ti"].xcom_push(key="batch_id",     value=batch_id)
    context["ti"].xcom_push(key="valid_records", value=all_valid_records)


def task_load_to_mongodb(**context):
    """
    Pulls validated records from XCom and upserts them
    into the curated MongoDB collections.
    """
    from app.loaders.mongo_loader import upsert_records
    from app.utils.config import Config
    from app.utils.logger import get_logger

    logger = get_logger(__name__)

    ti            = context["ti"]
    valid_records = ti.xcom_pull(key="valid_records", task_ids="ingest_and_validate")
    batch_id      = ti.xcom_pull(key="batch_id",      task_ids="ingest_and_validate")

    collection_map = {
        "electricity": Config.ELECTRICITY_COLLECTION,
        "petroleum":   Config.FUEL_COLLECTION,
        "natural_gas": Config.NATURAL_GAS_COLLECTION,
    }

    total_upserted = 0

    for product_type, records in valid_records.items():
        if not records:
            continue
        collection_name = collection_map[product_type]
        summary         = upsert_records(records, collection_name)
        total_upserted += summary.get("upserted", 0)

    logger.info(f"Load complete — total upserted: {total_upserted}")
    context["ti"].xcom_push(key="total_upserted", value=total_upserted)


def task_generate_report(**context):
    """
    Saves a pipeline run record to MongoDB after a successful load.
    """
    from datetime import datetime, timezone
    from app.loaders.mongo_loader import save_pipeline_run
    from app.utils.logger import get_logger

    logger = get_logger(__name__)

    ti             = context["ti"]
    batch_id       = ti.xcom_pull(key="batch_id",      task_ids="ingest_and_validate")
    total_upserted = ti.xcom_pull(key="total_upserted", task_ids="load_to_mongodb")

    run_metadata = {
        "batch_id":         batch_id,
        "dag_run_id":       context["run_id"],
        "status":           "success",
        "started_at":       context["logical_date"],
        "finished_at":      datetime.now(timezone.utc),
        "total_upserted":   total_upserted or 0,
        "source":           "airflow_dag",
    }

    save_pipeline_run(run_metadata)
    logger.info(f"Pipeline report saved — batch_id: {batch_id}")


# ------------------------------------------------------------------ #
# DAG definition                                                       #
# ------------------------------------------------------------------ #
with DAG(
    dag_id="energy_pipeline",
    description="Daily EIA energy price ingestion pipeline",
    default_args=default_args,
    schedule="0 6 * * *",        # runs every day at 6am
    start_date=datetime(2024, 1, 1),
    catchup=False,               # don't backfill missed runs
    tags=["energy", "eia", "pipeline"],
) as dag:

    ingest_and_validate = PythonOperator(
        task_id="ingest_and_validate",
        python_callable=task_ingest_and_validate,
    )

    load_to_mongodb = PythonOperator(
        task_id="load_to_mongodb",
        python_callable=task_load_to_mongodb,
    )

    generate_report = PythonOperator(
        task_id="generate_report",
        python_callable=task_generate_report,
    )

    # Task dependency chain
    ingest_and_validate >> load_to_mongodb >> generate_report