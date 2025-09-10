"""
E-commerce Batch Processing Pipeline
Daily ETL pipeline for processing e-commerce data
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.models import Variable

# Default arguments
default_args = {
    'owner': 'data-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

# DAG definition
dag = DAG(
    'ecommerce_batch_pipeline',
    default_args=default_args,
    description='Daily e-commerce data processing pipeline',
    schedule_interval=None,  # Manual trigger for now
    catchup=False,
    tags=['ecommerce', 'batch', 'etl']
)

def check_s3_data(**context):
    """Check if data exists in S3"""
    import boto3
    
    try:
        DATA_LAKE_BUCKET = Variable.get("DATA_LAKE_BUCKET")
        s3 = boto3.client('s3')
        
        # List objects in raw data folder
        response = s3.list_objects_v2(Bucket=DATA_LAKE_BUCKET, Prefix='raw/')
        
        if 'Contents' in response:
            files = [obj['Key'] for obj in response['Contents']]
            print(f"Found {len(files)} files in S3:")
            for file in files[:10]:  # Show first 10 files
                print(f"  - {file}")
            return True
        else:
            print("No files found in S3 raw data folder")
            return False
            
    except Exception as e:
        print(f"Error checking S3 data: {str(e)}")
        return False

def process_sample_data(**context):
    """Process sample data using boto3"""
    import boto3
    import pandas as pd
    from io import StringIO
    
    try:
        DATA_LAKE_BUCKET = Variable.get("DATA_LAKE_BUCKET")
        s3 = boto3.client('s3')
        
        # Read orders data
        orders_obj = s3.get_object(Bucket=DATA_LAKE_BUCKET, Key='raw/orders.csv')
        orders_df = pd.read_csv(StringIO(orders_obj['Body'].read().decode('utf-8')))
        
        # Simple processing - calculate total amount
        orders_df['total_amount'] = pd.to_numeric(orders_df['quantity']) * pd.to_numeric(orders_df['price'])
        
        # Create summary
        summary = {
            'total_orders': len(orders_df),
            'total_revenue': orders_df['total_amount'].sum(),
            'avg_order_value': orders_df['total_amount'].mean()
        }
        
        print(f"Processing Summary:")
        print(f"  Total Orders: {summary['total_orders']}")
        print(f"  Total Revenue: ${summary['total_revenue']:.2f}")
        print(f"  Average Order Value: ${summary['avg_order_value']:.2f}")
        
        # Save processed summary to S3
        summary_csv = f"order_id,metric,value\n"
        summary_csv += f"summary,total_orders,{summary['total_orders']}\n"
        summary_csv += f"summary,total_revenue,{summary['total_revenue']:.2f}\n"
        summary_csv += f"summary,avg_order_value,{summary['avg_order_value']:.2f}\n"
        
        s3.put_object(
            Bucket=DATA_LAKE_BUCKET,
            Key=f"processed/order_summary_{context['ds']}.csv",
            Body=summary_csv
        )
        
        print(f"Processed data saved to s3://{DATA_LAKE_BUCKET}/processed/order_summary_{context['ds']}.csv")
        return True
        
    except Exception as e:
        print(f"Error processing data: {str(e)}")
        raise

# Task 1: Check S3 data
check_data = PythonOperator(
    task_id='check_s3_data',
    python_callable=check_s3_data,
    dag=dag
)

# Task 2: Process sample data
process_data = PythonOperator(
    task_id='process_sample_data',
    python_callable=process_sample_data,
    dag=dag
)

# Task 3: List processed files
list_processed = BashOperator(
    task_id='list_processed_files',
    bash_command='echo "Pipeline completed successfully! Check S3 for processed files."',
    dag=dag
)

# Define task dependencies
check_data >> process_data >> list_processed