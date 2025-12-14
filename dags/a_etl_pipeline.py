from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.models import Variable
import sys
import os

scripts_path = os.path.join(os.path.dirname(__file__), '..', 'scripts')
if scripts_path not in sys.path:
    sys.path.insert(0, scripts_path)

from extract import extract_data
from transform import transform_data_with_llm
from load import load_records_to_database


default_args = {
    'owner': 'etl_team',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


def extract_task():
    """
    Extraction task that reads raw unstructured data.
    """
    use_file = Variable.get('USE_FILE_SOURCE', default_var='false').lower() == 'true'
    file_path = Variable.get('DATA_FILE_PATH', default_var=None)
    
    raw_records = extract_data(use_file=use_file, file_path=file_path)
    
    return raw_records


def transform_task(**context):
    """
    Transformation task that processes raw data using LLM.
    """
    ti = context['ti']
    raw_records = ti.xcom_pull(task_ids='extract_data_task')
    
    if not raw_records:
        raise ValueError("No raw records received from extraction task")
    
    structured_records = transform_data_with_llm(raw_records)
    
    return [record.model_dump() for record in structured_records]


def load_task(**context):
    """
    Loading task that inserts structured records into the database.
    """
    ti = context['ti']
    structured_records_dicts = ti.xcom_pull(task_ids='transform_data_task')
    
    if not structured_records_dicts:
        raise ValueError("No structured records received from transformation task")
    
    from schema import StructuredRecord
    structured_records = [StructuredRecord(**record_dict) for record_dict in structured_records_dicts]
    
    loaded_count = load_records_to_database(structured_records)
    
    return loaded_count


with DAG(
    'a_etl_pipeline',
    default_args=default_args,
    description='AI-powered ETL pipeline for unstructured data processing',
    schedule_interval=timedelta(hours=1),
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['etl', 'llm', 'data-processing'],
) as dag:
    
    extract_data_task = PythonOperator(
        task_id='extract_data_task',
        python_callable=extract_task,
    )
    
    transform_data_task = PythonOperator(
        task_id='transform_data_task',
        python_callable=transform_task,
    )
    
    load_data_task = PythonOperator(
        task_id='load_data_task',
        python_callable=load_task,
    )
    
    extract_data_task >> transform_data_task >> load_data_task

