import pandas as pd
import logging

logger = logging.getLogger("etl.transform")

def transform(df: pd.DataFrame) -> dict:
    logger.info("Starting transformation...")

    # ── Clean ────────────────────────────────────────────
    df = df.drop_duplicates(subset="order_id")
    df = df[df["total_amount"] > 0]
    df["order_date"] = pd.to_datetime(df["order_date"])

    # ── Enrich ───────────────────────────────────────────
    df["year"]        = df["order_date"].dt.year
    df["month"]       = df["order_date"].dt.month
    df["month_name"]  = df["order_date"].dt.strftime("%b")
    df["quarter"]     = df["order_date"].dt.quarter
    df["day_of_week"] = df["order_date"].dt.day_name()
    df["week_number"] = df["order_date"].dt.isocalendar().week.astype(int)

    # ── Fact Table: Orders ────────────────────────────────
    fact_orders = df[[
        "order_id", "order_date", "customer_id", "city", "state",
        "city_tier", "category", "product", "quantity", "unit_price",
        "gross_amount", "discount_pct", "discount_amt", "net_amount",
        "gst_amount", "total_amount", "payment_method", "status",
        "is_weekend", "year", "month", "quarter", "week_number"
    ]].copy()

    # ── Dim Table: Customers ──────────────────────────────
    dim_customers = df.groupby("customer_id").agg(
        customer_name   = ("customer_name", "first"),
        city            = ("city", "first"),
        state           = ("state", "first"),
        city_tier       = ("city_tier", "first"),
        total_orders    = ("order_id", "count"),
        total_spent     = ("total_amount", "sum"),
        first_order     = ("order_date", "min"),
        last_order      = ("order_date", "max"),
    ).reset_index()

    # Customer segments
    def segment(spent):
        if spent >= 50000: return "Premium"
        elif spent >= 20000: return "Regular"
        else: return "Occasional"

    dim_customers["segment"] = dim_customers["total_spent"].apply(segment)

    # ── Dim Table: Products ───────────────────────────────
    dim_products = df.groupby(["product", "category"]).agg(
        total_sold      = ("quantity", "sum"),
        total_revenue   = ("total_amount", "sum"),
        avg_price       = ("unit_price", "mean"),
        avg_discount    = ("discount_pct", "mean"),
        return_count    = ("status", lambda x: (x == "Returned").sum()),
    ).reset_index()

    # ── Daily Summary ─────────────────────────────────────
    daily_summary = df.groupby("order_date").agg(
        total_orders    = ("order_id", "count"),
        total_revenue   = ("total_amount", "sum"),
        total_discount  = ("discount_amt", "sum"),
        total_gst       = ("gst_amount", "sum"),
        avg_order_value = ("total_amount", "mean"),
        delivered       = ("status", lambda x: (x == "Delivered").sum()),
        returned        = ("status", lambda x: (x == "Returned").sum()),
        cancelled       = ("status", lambda x: (x == "Cancelled").sum()),
    ).reset_index()

    logger.info(f"✅ fact_orders:    {len(fact_orders):,} rows")
    logger.info(f"✅ dim_customers:  {len(dim_customers):,} rows")
    logger.info(f"✅ dim_products:   {len(dim_products):,} rows")
    logger.info(f"✅ daily_summary:  {len(daily_summary):,} rows")

    return {
        "fact_orders":   fact_orders,
        "dim_customers": dim_customers,
        "dim_products":  dim_products,
        "daily_summary": daily_summary,
    }