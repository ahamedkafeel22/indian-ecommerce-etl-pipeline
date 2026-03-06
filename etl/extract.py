import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("etl.extract")

def extract(filepath: str = "data/raw_orders.csv") -> pd.DataFrame:
    logger.info(f"Extracting data from {filepath}")
    df = pd.read_csv(filepath, parse_dates=["order_date"])
    logger.info(f"Extracted {len(df):,} records")
    return df