import logging
import time
from etl.extract   import extract
from etl.transform import transform
from etl.load      import load

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("etl.pipeline")

def run_pipeline():
    start = time.time()
    logger.info("🚀 Starting ETL Pipeline...")

    # Extract
    raw_df = extract("data/raw_orders.csv")

    # Transform
    tables = transform(raw_df)

    # Load
    load(tables)

    elapsed = round(time.time() - start, 2)
    logger.info(f"✅ Pipeline complete in {elapsed}s")
    logger.info(f"   Tables loaded: {list(tables.keys())}")

if __name__ == "__main__":
    run_pipeline()