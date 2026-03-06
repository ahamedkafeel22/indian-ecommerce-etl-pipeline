import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

st.set_page_config(
    page_title="E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# ── DB Connection ─────────────────────────────────────────────────────────────
@st.cache_resource
def get_engine():
    url = f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    return create_engine(url)

@st.cache_data
def query(sql):
    return pd.read_sql(sql, get_engine())

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🛒 Indian E-Commerce Analytics Dashboard")
st.markdown("**ETL Pipeline → PostgreSQL → Analytics | 58,982 orders | 2023-2024**")
st.markdown("---")

# ── KPI Cards ─────────────────────────────────────────────────────────────────
kpi = query("""
    SELECT
        COUNT(*)                          AS total_orders,
        ROUND(SUM(total_amount)::numeric, 0)        AS total_revenue,
        ROUND(AVG(total_amount)::numeric, 0)        AS avg_order_value,
        COUNT(DISTINCT customer_id)       AS unique_customers,
        ROUND(100.0 * SUM(CASE WHEN status='Returned'  THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate,
        ROUND(100.0 * SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_rate
    FROM fact_orders
""")

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("📦 Total Orders",     f"{int(kpi['total_orders'][0]):,}")
c2.metric("💰 Total Revenue",    f"₹{int(kpi['total_revenue'][0])/1e7:.1f}Cr")
c3.metric("🧾 Avg Order Value",  f"₹{int(kpi['avg_order_value'][0]):,}")
c4.metric("👥 Customers",        f"{int(kpi['unique_customers'][0]):,}")
c5.metric("↩️ Return Rate",      f"{kpi['return_rate'][0]}%")
c6.metric("❌ Cancel Rate",      f"{kpi['cancel_rate'][0]}%")

st.markdown("---")

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Sales Trends",
    "🏙️ City Analysis",
    "📦 Category Analysis",
    "👥 Customer Segments",
    "💳 Payment Analysis"
])

# ── Tab 1: Sales Trends ───────────────────────────────────────────────────────
with tab1:
    st.subheader("Daily Revenue Trend")
    daily = query("""
        SELECT order_date, total_revenue, total_orders, avg_order_value
        FROM daily_summary ORDER BY order_date
    """)

    fig = px.line(daily, x="order_date", y="total_revenue",
                 title="Daily Revenue (₹)",
                 labels={"total_revenue": "Revenue (₹)", "order_date": "Date"},
                 color_discrete_sequence=["#1f77b4"])
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        monthly = query("""
            SELECT
                EXTRACT(YEAR FROM order_date)  AS year,
                EXTRACT(MONTH FROM order_date) AS month,
                TO_CHAR(DATE_TRUNC('month', order_date), 'Mon YYYY') AS month_label,
                SUM(total_revenue) AS revenue,
                SUM(total_orders)  AS orders
            FROM daily_summary
            GROUP BY
                EXTRACT(YEAR FROM order_date),
                EXTRACT(MONTH FROM order_date),
                DATE_TRUNC('month', order_date)
            ORDER BY DATE_TRUNC('month', order_date)
        """)
        fig2 = px.bar(monthly, x="month_label", y="revenue",
                     title="Monthly Revenue",
                     color="revenue", color_continuous_scale="Blues",
                     labels={"revenue": "Revenue (₹)", "month_label": "Month"})
        fig2.update_layout(height=350, xaxis_tickangle=45)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        yearly = query("""
            SELECT
                EXTRACT(YEAR FROM order_date) AS year,
                SUM(total_revenue) AS revenue,
                SUM(total_orders)  AS orders
            FROM daily_summary
            GROUP BY EXTRACT(YEAR FROM order_date)
            ORDER BY EXTRACT(YEAR FROM order_date)
        """)
        fig3 = px.bar(yearly, x="year", y="revenue",
                     title="Year-over-Year Revenue",
                     color="year", color_discrete_sequence=["#1f77b4", "#ff7f0e"],
                     labels={"revenue": "Revenue (₹)", "year": "Year"},
                     text_auto=True)
        fig3.update_layout(height=350)
        st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: City Analysis ──────────────────────────────────────────────────────
with tab2:
    st.subheader("Revenue by City")
    city_data = query("""
        SELECT city, state, city_tier,
               COUNT(*)                AS total_orders,
               ROUND(SUM(total_amount)::numeric, 0) AS revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order
        FROM fact_orders
        GROUP BY city, state, city_tier
        ORDER BY revenue DESC
    """)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(city_data, x="city", y="revenue",
                    title="Revenue by City",
                    color="city_tier",
                    color_continuous_scale="Blues",
                    labels={"revenue": "Revenue (₹)", "city": "City"})
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.pie(city_data, values="revenue", names="city",
                     title="Revenue Share by City")
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)

    st.dataframe(city_data, use_container_width=True)

# ── Tab 3: Category Analysis ──────────────────────────────────────────────────
with tab3:
    st.subheader("Category Performance")
    cat_data = query("""
        SELECT category,
               COUNT(*)                AS total_orders,
               ROUND(SUM(total_amount)::numeric, 0) AS revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order,
               ROUND(AVG(discount_pct)::numeric, 1) AS avg_discount,
               ROUND(100.0 * SUM(CASE WHEN status='Returned' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate
        FROM fact_orders
        GROUP BY category ORDER BY revenue DESC
    """)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(cat_data, x="category", y="revenue",
                    title="Revenue by Category",
                    color="revenue", color_continuous_scale="Viridis",
                    labels={"revenue": "Revenue (₹)"})
        fig.update_layout(height=380, xaxis_tickangle=30)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.scatter(cat_data, x="avg_discount", y="return_rate",
                         size="total_orders", color="category",
                         title="Discount % vs Return Rate",
                         labels={"avg_discount": "Avg Discount %",
                                 "return_rate": "Return Rate %"})
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)

    st.dataframe(cat_data, use_container_width=True)

# ── Tab 4: Customer Segments ──────────────────────────────────────────────────
with tab4:
    st.subheader("Customer Segmentation")
    seg_data = query("""
        SELECT segment,
               COUNT(*)                     AS customers,
               ROUND(AVG(total_spent)::numeric, 0)  AS avg_spent,
               ROUND(AVG(total_orders)::numeric, 1) AS avg_orders
        FROM dim_customers
        GROUP BY segment ORDER BY avg_spent DESC
    """)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(seg_data, values="customers", names="segment",
                    title="Customer Segments",
                    color_discrete_sequence=["#2ecc71", "#3498db", "#e74c3c"])
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.bar(seg_data, x="segment", y="avg_spent",
                     title="Avg Spend per Segment",
                     color="segment",
                     color_discrete_sequence=["#2ecc71", "#3498db", "#e74c3c"],
                     labels={"avg_spent": "Avg Spend (₹)"},
                     text_auto=True)
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)

    st.dataframe(seg_data, use_container_width=True)

# ── Tab 5: Payment Analysis ───────────────────────────────────────────────────
with tab5:
    st.subheader("Payment Method Analysis")
    pay_data = query("""
        SELECT payment_method,
               COUNT(*)                AS total_orders,
               ROUND(SUM(total_amount)::numeric, 0) AS revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order
        FROM fact_orders
        GROUP BY payment_method ORDER BY total_orders DESC
    """)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.pie(pay_data, values="total_orders", names="payment_method",
                    title="Orders by Payment Method")
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.bar(pay_data, x="payment_method", y="revenue",
                     title="Revenue by Payment Method",
                     color="payment_method",
                     labels={"revenue": "Revenue (₹)"},
                     text_auto=True)
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)

    st.dataframe(pay_data, use_container_width=True)