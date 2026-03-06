from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, '/opt/airflow')

default_args = {
    'owner': 'kafeel',
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
    'email_on_failure': False,
}

def run_extract(**context):
    from etl.extract import extract
    df = extract('/opt/airflow/data/raw_orders.csv')
    context['ti'].xcom_push(key='record_count', value=len(df))
    print(f"✅ Extracted {len(df):,} records")

def run_validate(**context):
    from etl.extract import extract
    from etl.validate import validate_dataframe
    df = extract('/opt/airflow/data/raw_orders.csv')
    validated = validate_dataframe(df)
    print(f"✅ Validated {len(validated):,} records")

def run_transform(**context):
    from etl.extract import extract
    from etl.validate import validate_dataframe
    from etl.transform import transform
    df = extract('/opt/airflow/data/raw_orders.csv')
    validated = validate_dataframe(df)
    tables = transform(validated)
    for name, t in tables.items():
        print(f"✅ {name}: {len(t):,} rows")

def run_load(**context):
    from etl.extract import extract
    from etl.validate import validate_dataframe
    from etl.transform import transform
    from etl.load import load
    import os
    os.environ['DB_HOST'] = 'postgres'
    os.environ['DB_PORT'] = '5432'
    os.environ['DB_NAME'] = 'airflow'
    os.environ['DB_USER'] = 'airflow'
    os.environ['DB_PASSWORD'] = 'airflow'
    df = extract('/opt/airflow/data/raw_orders.csv')
    validated = validate_dataframe(df)
    tables = transform(validated)
    load(tables)
    print("✅ All tables loaded to PostgreSQL!")

def run_summary(**context):
    record_count = context['ti'].xcom_pull(key='record_count', task_ids='extract')
    print(f"🎉 Pipeline complete!")
    print(f"   Records processed: {record_count:,}")
    print(f"   Tables: fact_orders, dim_customers, dim_products, daily_summary")

with DAG(
    dag_id='ecommerce_etl_pipeline',
    default_args=default_args,
    description='Indian E-Commerce ETL Pipeline',
    schedule='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['etl', 'ecommerce', 'india'],
) as dag:

    extract_task = PythonOperator(
        task_id='extract',
        python_callable=run_extract,
    )

    validate_task = PythonOperator(
        task_id='validate',
        python_callable=run_validate,
    )

    transform_task = PythonOperator(
        task_id='transform',
        python_callable=run_transform,
    )

    load_task = PythonOperator(
        task_id='load',
        python_callable=run_load,
    )

    summary_task = PythonOperator(
        task_id='summary',
        python_callable=run_summary,
    )

    extract_task >> validate_task >> transform_task >> load_task >> summary_task