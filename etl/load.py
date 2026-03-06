import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import logging

load_dotenv()
logger = logging.getLogger("etl.load")

def get_engine():
    host     = os.getenv("DB_HOST", "localhost")
    port     = os.getenv("DB_PORT", "5432")
    db       = os.getenv("DB_NAME", "ecommerce_dw")
    user     = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD")
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)

def load(tables: dict):
    engine = get_engine()
    logger.info("Connected to PostgreSQL")

    for table_name, df in tables.items():
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=1000
        )
        logger.info(f"✅ Loaded {table_name}: {len(df):,} rows")

    # Create indexes for performance
    with engine.connect() as conn:
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_date     ON fact_orders(order_date)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_category ON fact_orders(category)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_city     ON fact_orders(city)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_orders_status   ON fact_orders(status)"))
        conn.commit()
    logger.info("✅ Indexes created")
    engine.dispose()