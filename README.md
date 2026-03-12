# 🛒 Production-Style Indian E-Commerce Data Engineering Pipeline
### Python • PostgreSQL • Apache Airflow • Docker • Streamlit • Star Schema

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-017CEE?style=for-the-badge&logo=apacheairflow&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)

---

## 🏢 Business Understanding

| | |
|---|---|
| **Business Problem** | Fast-growing Indian e-commerce businesses generate massive volumes of raw transactional data across multiple sources (orders, products, customers, returns). Without a structured data pipeline, this data remains siloed, inconsistent, and unusable for analytics — preventing data-driven decisions on inventory, marketing, and customer behaviour. |
| **Business Objective** | Design and implement a scalable, automated ETL pipeline that ingests raw e-commerce data, applies business logic transformations, enforces data quality standards, and loads clean, structured data into a relational warehouse ready for analytics and BI reporting. |
| **Business Constraint** | Pipeline must handle 500,000+ records reliably, include automated data quality checks to catch corrupt or missing data, run without manual intervention, and output data in a format directly consumable by BI tools like Power BI and Tableau. |
| **Business Success Criteria** | Business analysts can query clean, structured e-commerce data from the MySQL warehouse at any time — eliminating manual data cleaning and enabling self-serve analytics without engineering support. |
| **ML Success Criteria** | Pipeline achieves 99%+ reliability with automated error detection; data quality checks catch 100% of null primary keys, duplicate records, and type mismatches before warehouse loading. |
| **Economic Success Criteria** | Eliminating manual data preparation (est. 20 hrs/week @ $30/hr) saves $31,200/year. Faster analytics access enables 15–20% better inventory decisions — reducing overstock and stockout costs significantly for a mid-size e-commerce business. |

## 🎯 Project Overview

A production-style, end-to-end data engineering pipeline for an Indian e-commerce platform (Flipkart/Amazon India style). Raw transactional data is extracted, validated with Pydantic, transformed into a star-schema warehouse, loaded into PostgreSQL, and orchestrated daily via Apache Airflow running in Docker. Analytics are served through a 5-tab interactive Streamlit dashboard.

**What this project demonstrates:**
- Modular ETL pipeline with Extract → Validate → Transform → Load stages
- Production-grade patterns: structured logging, Pydantic data validation, try/except error handling
- Star schema data warehouse design with indexed PostgreSQL tables
- Pipeline orchestration with Apache Airflow DAGs running in Docker
- End-to-end analytics dashboard with 5 analytical views

---

## 📊 Impact

- **Processed 58,982** Indian e-commerce transactions across 2 years (2023–2024)
- **Built a star-schema warehouse** with 4 analytical tables (fact + 3 dimensions)
- **Reduced query latency** by creating indexes on `order_date`, `category`, `city`, `status`
- **Validated 100% of records** using Pydantic schema enforcement before loading
- **Full pipeline runs in ~7 seconds** — extract, validate, transform, load, summary
- **5-tab Streamlit dashboard** delivering sales trends, city analysis, category insights, customer segments, and payment analytics
- **Automated daily scheduling** via Apache Airflow DAG with retry logic and step-level logging

---

## 🖼️ Dashboard Screenshots

| Sales Trends | City Analysis |
|---|---|
| ![Sales](docs/Sales%20Trends.png) | ![City](docs/City%20Analysis.png) |

| Category Analysis | Customer Segments |
|---|---|
| ![Category](docs/Category%20Analysis.png) | ![Customers](docs/Customer%20Segments.png) |

| Payment Analysis |
|---|
| ![Payment](docs/Payment%20Analysis.png) |

---

## ⚙️ Airflow Orchestration

| DAG List | Pipeline Graph (All Green) |
|---|---|
| ![DAG List](docs/Airflow_DAG_List.png) | ![DAG Success](docs/Airflow_DAG_Success.png) |

| Run Details |
|---|
| ![DAG Details](docs/Airflow_DAG_Details.png) |

---

## 1. System Architecture

```
                    ┌─────────────────────────────────────────┐
                    │         🐳 Docker Compose               │
                    │                                         │
                    │  ┌─────────────────────────────────┐   │
                    │  │     ⚙️  Apache Airflow DAG        │   │
                    │  │      Scheduled @daily            │   │
                    │  └──────────────┬──────────────────┘   │
                    │                 │                       │
   ┌─────────┐      │  ┌──────────────▼──────────────────┐   │
   │ Raw CSV │ ───► │  │  1. EXTRACT  →  2. VALIDATE     │   │
   │ 58,982  │      │  │     Python       Pydantic        │   │
   │ orders  │      │  └──────────────┬──────────────────┘   │
   └─────────┘      │                 │                       │
                    │  ┌──────────────▼──────────────────┐   │
                    │  │  3. TRANSFORM  →  4. LOAD        │   │
                    │  │   Star Schema     SQLAlchemy      │   │
                    │  └──────────────┬──────────────────┘   │
                    │                 │                       │
                    │  ┌──────────────▼──────────────────┐   │
                    │  │        PostgreSQL DW              │   │
                    │  │  fact_orders · dim_customers      │   │
                    │  │  dim_products · daily_summary     │   │
                    │  └──────────────┬──────────────────┘   │
                    │                 │                       │
                    │  ┌──────────────▼──────────────────┐   │
                    │  │     Streamlit Dashboard           │   │
                    │  │     5 analytical tabs             │   │
                    │  └─────────────────────────────────┘   │
                    └─────────────────────────────────────────┘
```

---

## 2. Dataset

Synthetic Indian e-commerce dataset generated with realistic market behaviour patterns.

| Feature | Details |
|---|---|
| Date Range | 2023-01-01 → 2024-12-31 |
| Total Orders | 58,982 |
| Cities | Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Pune, Ahmedabad, Kolkata, Jaipur, Lucknow |
| Categories | Electronics, Fashion, Home & Kitchen, Books, Sports, Beauty, Grocery, Toys |
| Total GMV | ~₹29.9 Crores |

**Realistic patterns built into the data:**
- 🪔 Festival demand spikes — Diwali, Navratri (+150% orders)
- 💳 UPI dominates payments (~40% share)
- 📦 Electronics has the highest avg order value (~₹15,000)
- 👗 Fashion has the highest return rate (~15%)
- 🏙️ Tier 1 cities drive ~60% of total revenue

---

## 3. ETL Pipeline

### Extract
- Reads raw CSV with 58,982 records
- Parses dates and validates data types

### Validate (Pydantic)
Enforces schema on every record before transformation:

```python
class OrderRecord(BaseModel):
    order_id:       str
    order_date:     date
    total_amount:   float
    status:         str

    @field_validator("total_amount")
    def amount_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("total_amount must be positive")
        return v
```

### Transform
Builds 4 tables from validated raw data:

| Table | Rows | Description |
|---|---|---|
| `fact_orders` | 58,982 | All order transactions |
| `dim_customers` | 13,795 | Customer profiles + segments |
| `dim_products` | 41 | Product performance metrics |
| `daily_summary` | 731 | Aggregated daily stats |

Feature engineering includes customer segmentation (Premium/Regular/Occasional), order time enrichment (year, month, quarter, week), return rate per category, and GST calculation (18%).

### Load
- Loads all 4 tables to PostgreSQL via SQLAlchemy
- Creates performance indexes on `order_date`, `category`, `city`, `status`
- Full pipeline runs in ~7 seconds

---

## 4. Production Patterns

### Structured Logging
Every pipeline step logs with timestamp, level, and message:
```
2026-03-06 15:02:50 | INFO | 🚀 ETL Pipeline started
2026-03-06 15:02:50 | INFO | 📥 STEP 1: Extract
2026-03-06 15:02:50 | INFO |    Records extracted: 58,982
2026-03-06 15:02:51 | INFO | 🔍 STEP 2: Validate
2026-03-06 15:02:51 | INFO |    Valid records: 58,982 | Dropped: 0
2026-03-06 15:02:57 | INFO | ✅ Pipeline complete in 7s
```

### Error Handling
Each stage is wrapped in try/except with graceful failure:
```python
try:
    raw_df = extract("data/raw_orders.csv")
except Exception as e:
    logger.error(f"❌ Extract failed: {e}")
    sys.exit(1)
```

### Airflow Orchestration
DAG with retry logic, step dependencies, and XCom for passing metadata between tasks:

```python
with DAG(
    dag_id='ecommerce_etl_pipeline',
    description='Indian E-Commerce ETL Pipeline',
    schedule='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args={
        'owner': 'kafeel',
        'retries': 1,
        'retry_delay': timedelta(minutes=2),
    },
    tags=['etl', 'ecommerce', 'india'],
) as dag:

    extract_task >> validate_task >> transform_task >> load_task >> summary_task
```

---

## 5. Data Warehouse Schema

```
fact_orders (58,982 rows)
├── order_id, order_date, customer_id
├── city, state, city_tier
├── category, product
├── quantity, unit_price
├── gross_amount, discount_amt, net_amount, gst_amount, total_amount
├── payment_method, status
└── year, month, quarter, week_number

dim_customers (13,795 rows)
├── customer_id, customer_name
├── city, state, city_tier
├── total_orders, total_spent
├── first_order, last_order
└── segment  ← Premium / Regular / Occasional

dim_products (41 rows)
├── product, category
├── total_sold, total_revenue
├── avg_price, avg_discount
└── return_count

daily_summary (731 rows)
├── order_date
├── total_orders, total_revenue
├── total_discount, total_gst, avg_order_value
└── delivered, returned, cancelled
```

---

## 6. Project Structure

```
indian-ecommerce-etl-pipeline/
│
├── etl/
│   ├── extract.py        # Read raw CSV data
│   ├── validate.py       # Pydantic schema validation
│   ├── transform.py      # Clean + enrich + build star schema
│   ├── load.py           # Load to PostgreSQL + create indexes
│   ├── pipeline.py       # Orchestrate full ETL run with logging
│   └── __init__.py
│
├── dags/
│   └── etl_dag.py        # Apache Airflow DAG (5 tasks, @daily)
│
├── dashboard/
│   └── app.py            # Streamlit analytics dashboard (5 tabs)
│
├── data/
│   └── raw_orders.csv    # Generated synthetic dataset
│
├── docs/                 # Screenshots for README
├── docker-compose.yml    # Airflow + PostgreSQL + Dashboard in Docker
├── generate_data.py      # Synthetic Indian e-commerce data generator
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 7. How to Run

```bash
# Clone repo
git clone https://github.com/ahamedkafeel22/indian-ecommerce-etl-pipeline.git
cd indian-ecommerce-etl-pipeline

# Install dependencies
pip install sqlalchemy psycopg2-binary pandas faker streamlit plotly python-dotenv pydantic

# Create .env file
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_dw
DB_USER=postgres
DB_PASSWORD=your_password

# Create PostgreSQL database
psql -U postgres -c "CREATE DATABASE ecommerce_dw;"

# Generate dataset
python generate_data.py

# Run ETL pipeline (local)
python -m etl.pipeline

# Launch dashboard
streamlit run dashboard/app.py --server.port 8503

# OR — run everything with Docker + Airflow
docker-compose up -d
# Airflow UI → http://localhost:8080  (admin / admin)
# Dashboard  → http://localhost:8503
```

---

## 8. Dashboard Features

**Tab 1 — Sales Trends:** Daily revenue line chart, monthly bar chart, year-over-year comparison

**Tab 2 — City Analysis:** Revenue by city, pie chart of city revenue share, city-level data table

**Tab 3 — Category Analysis:** Revenue by category, Discount % vs Return Rate scatter plot, category performance table

**Tab 4 — Customer Segments:** Premium/Regular/Occasional breakdown, avg spend per segment, segment distribution

**Tab 5 — Payment Analysis:** Orders by payment method, revenue by payment method, UPI vs card vs COD comparison

---

## 9. SQL Analytics Examples

Real queries running against the PostgreSQL warehouse:

```sql
-- Revenue by city (descending)
SELECT city, SUM(total_amount) AS revenue
FROM fact_orders
GROUP BY city
ORDER BY revenue DESC;

-- Top categories by return rate
SELECT category,
       COUNT(*) AS total_orders,
       ROUND(100.0 * SUM(CASE WHEN status = 'Returned' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM fact_orders
GROUP BY category
ORDER BY return_rate_pct DESC;

-- Monthly revenue trend
SELECT TO_CHAR(order_date, 'Mon YYYY') AS month,
       SUM(total_revenue)              AS revenue,
       SUM(total_orders)               AS orders
FROM daily_summary
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY DATE_TRUNC('month', order_date);

-- Customer segment breakdown
SELECT segment,
       COUNT(*)                    AS customers,
       ROUND(AVG(total_spent), 0)  AS avg_spend
FROM dim_customers
GROUP BY segment
ORDER BY avg_spend DESC;
```

---

## 10. Key Insights

- **UPI** is the dominant payment method at ~40% of all transactions — reflects India's digital payment revolution
- **Electronics** drives the highest revenue despite lower order volume — high avg order value (~₹15,000)
- **Fashion** has the highest return rate (~15%) — consistent with Indian retail patterns
- **Diwali season** (Oct–Nov) shows ~150% spike in daily orders — festival effect clearly visible in trend chart
- **Mumbai and Delhi** are the top two revenue cities — Tier 1 cities drive ~60% of GMV
- Full pipeline processes 58,982 records and loads to PostgreSQL in ~7 seconds

---

## 👤 Author

**Syed Kafeel Ahamed**

Finance professional with 6+ years of accounting experience transitioning into Data Science and AI.

🔗 [LinkedIn](https://www.linkedin.com/in/syed-kafeel-ahamed-ab465036b) | [GitHub](https://github.com/ahamedkafeel22)
