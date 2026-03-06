import pandas as pd
import logging

logger = logging.getLogger("etl.validate")

def validate_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("🔍 Validating data...")
    original = len(df)

    # Remove duplicates
    df = df.drop_duplicates(subset="order_id")

    # Remove invalid amounts
    df = df[df["total_amount"] > 0]

    # Valid statuses only
    valid_statuses = ["Delivered", "Returned", "Cancelled"]
    df = df[df["status"].isin(valid_statuses)]

    # Remove nulls in key columns
    df = df.dropna(subset=["order_id", "customer_id", "order_date", "total_amount"])

    dropped = original - len(df)
    if dropped > 0:
        logger.warning(f"⚠️  Dropped {dropped} invalid records")

    logger.info(f"✅ Validation complete: {len(df):,} valid records")
    return df.reset_index(drop=True)