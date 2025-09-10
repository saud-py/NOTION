from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
import boto3
import pandas as pd
import json
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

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

# Create DAG
dag = DAG(
    'advanced_ecommerce_pipeline',
    default_args=default_args,
    description='Advanced E-commerce Analytics Pipeline with ML',
    schedule_interval='@daily',
    catchup=False,
    tags=['ecommerce', 'analytics', 'ml']
)

def extract_and_validate_data(**context):
    """Extract data from S3 with quality checks"""
    s3 = boto3.client('s3')
    bucket_name = 'saud-data-lake-22xwu8nw'
    
    # Download files
    files = ['customers.csv', 'products.csv', 'orders.csv', 'events.json']
    data = {}
    
    for file in files:
        try:
            obj = s3.get_object(Bucket=bucket_name, Key=f'raw/{file}')
            
            # Handle different file formats
            if file.endswith('.json'):
                # Read JSON Lines format
                content = obj['Body'].read().decode('utf-8')
                json_lines = [json.loads(line) for line in content.strip().split('\n')]
                df = pd.DataFrame(json_lines)
            else:
                # Read CSV format
                df = pd.read_csv(obj['Body'])
            
            # Data quality checks
            if df.empty:
                raise ValueError(f"{file} is empty")
            
            # Check for required columns
            required_cols = {
                'customers.csv': ['customer_id', 'email'],
                'products.csv': ['product_id', 'product_name'],
                'orders.csv': ['order_id', 'customer_id'],
                'events.json': ['event_id', 'customer_id']
            }
            
            missing_cols = set(required_cols[file]) - set(df.columns)
            if missing_cols:
                raise ValueError(f"{file} missing columns: {missing_cols}")
            
            data[file.replace('.csv', '').replace('.json', '')] = df
            print(f"✅ {file}: {len(df)} records loaded and validated")
            
        except Exception as e:
            print(f"❌ Error loading {file}: {str(e)}")
            raise
    
    # Store validation results
    validation_results = {
        'timestamp': datetime.now().isoformat(),
        'files_processed': len(data),
        'total_records': sum(len(df) for df in data.values()),
        'quality_score': 100  # All checks passed
    }
    
    return validation_results

def customer_segmentation_analysis(**context):
    """Perform RFM analysis and customer segmentation"""
    s3 = boto3.client('s3')
    bucket_name = 'saud-data-lake-22xwu8nw'
    
    # Load data
    customers_obj = s3.get_object(Bucket=bucket_name, Key='raw/customers.csv')
    orders_obj = s3.get_object(Bucket=bucket_name, Key='raw/orders.csv')
    
    customers = pd.read_csv(customers_obj['Body'])
    orders = pd.read_csv(orders_obj['Body'])
    
    # Convert order_date to datetime and calculate total_amount
    orders['order_date'] = pd.to_datetime(orders['order_date'])
    orders['total_amount'] = orders['price'] * orders['quantity']
    
    # Calculate RFM metrics
    current_date = orders['order_date'].max()
    
    rfm = orders.groupby('customer_id').agg({
        'order_date': lambda x: (current_date - x.max()).days,  # Recency
        'order_id': 'count',  # Frequency
        'total_amount': 'sum'  # Monetary
    }).reset_index()
    
    rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']
    
    # Create RFM scores
    rfm['r_score'] = pd.qcut(rfm['recency'], 5, labels=[5,4,3,2,1])
    rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])
    rfm['m_score'] = pd.qcut(rfm['monetary'], 5, labels=[1,2,3,4,5])
    
    # Combine scores
    rfm['rfm_score'] = rfm['r_score'].astype(str) + rfm['f_score'].astype(str) + rfm['m_score'].astype(str)
    
    # Customer segmentation
    def segment_customers(row):
        if row['rfm_score'] in ['555', '554', '544', '545', '454', '455', '445']:
            return 'Champions'
        elif row['rfm_score'] in ['543', '444', '435', '355', '354', '345', '344', '335']:
            return 'Loyal Customers'
        elif row['rfm_score'] in ['512', '511', '422', '421', '412', '411', '311']:
            return 'Potential Loyalists'
        elif row['rfm_score'] in ['533', '532', '531', '523', '522', '521', '515', '514', '513', '425', '424', '413', '414', '415', '315', '314', '313']:
            return 'New Customers'
        elif row['rfm_score'] in ['155', '154', '144', '214', '215', '115', '114']:
            return 'At Risk'
        elif row['rfm_score'] in ['155', '154', '144', '214', '215', '115', '114']:
            return 'Cannot Lose Them'
        else:
            return 'Others'
    
    rfm['segment'] = rfm.apply(segment_customers, axis=1)
    
    # Merge with customer data
    customer_segments = customers.merge(rfm[['customer_id', 'segment', 'rfm_score']], on='customer_id', how='left')
    
    # Upload results to S3
    processed_bucket = 'saud-data-lake-22xwu8nw'
    
    # Convert to CSV and upload
    csv_buffer = customer_segments.to_csv(index=False)
    s3.put_object(
        Bucket=processed_bucket,
        Key=f'analytics/customer_segments_{datetime.now().strftime("%Y%m%d")}.csv',
        Body=csv_buffer
    )
    
    # Create summary statistics
    segment_summary = rfm['segment'].value_counts().to_dict()
    
    print("🎯 Customer Segmentation Complete:")
    for segment, count in segment_summary.items():
        print(f"  {segment}: {count} customers")
    
    return segment_summary

def product_performance_analysis(**context):
    """Analyze product performance and trends"""
    s3 = boto3.client('s3')
    bucket_name = 'saud-data-lake-22xwu8nw'
    
    # Load data
    products_obj = s3.get_object(Bucket=bucket_name, Key='raw/products.csv')
    orders_obj = s3.get_object(Bucket=bucket_name, Key='raw/orders.csv')
    
    products = pd.read_csv(products_obj['Body'])
    orders = pd.read_csv(orders_obj['Body'])
    
    # Calculate total_amount
    orders['total_amount'] = orders['price'] * orders['quantity']
    
    # Product performance metrics
    product_metrics = orders.groupby('product_id').agg({
        'order_id': 'count',  # Total orders
        'total_amount': ['sum', 'mean'],  # Revenue and avg order value
        'quantity': 'sum'  # Total quantity sold
    }).reset_index()
    
    # Flatten column names
    product_metrics.columns = ['product_id', 'total_orders', 'total_revenue', 'avg_order_value', 'total_quantity']
    
    # Merge with product details
    product_analysis = products.merge(product_metrics, on='product_id', how='left')
    product_analysis = product_analysis.fillna(0)
    
    # Calculate performance scores
    product_analysis['revenue_rank'] = product_analysis['total_revenue'].rank(ascending=False)
    product_analysis['quantity_rank'] = product_analysis['total_quantity'].rank(ascending=False)
    product_analysis['performance_score'] = (product_analysis['revenue_rank'] + product_analysis['quantity_rank']) / 2
    
    # Categorize products
    def categorize_product(row):
        if row['performance_score'] <= 50:
            return 'Top Performers'
        elif row['performance_score'] <= 150:
            return 'Good Performers'
        elif row['performance_score'] <= 300:
            return 'Average Performers'
        else:
            return 'Underperformers'
    
    product_analysis['category'] = product_analysis.apply(categorize_product, axis=1)
    
    # Upload results
    processed_bucket = 'saud-data-lake-22xwu8nw'
    csv_buffer = product_analysis.to_csv(index=False)
    s3.put_object(
        Bucket=processed_bucket,
        Key=f'analytics/product_performance_{datetime.now().strftime("%Y%m%d")}.csv',
        Body=csv_buffer
    )
    
    # Summary
    category_summary = product_analysis['category'].value_counts().to_dict()
    
    print("📊 Product Performance Analysis Complete:")
    for category, count in category_summary.items():
        print(f"  {category}: {count} products")
    
    return category_summary

def sales_forecasting(**context):
    """Generate sales forecasts using simple time series analysis"""
    s3 = boto3.client('s3')
    bucket_name = 'saud-data-lake-22xwu8nw'
    
    # Load orders data
    orders_obj = s3.get_object(Bucket=bucket_name, Key='raw/orders.csv')
    orders = pd.read_csv(orders_obj['Body'])
    
    # Calculate total_amount
    orders['total_amount'] = orders['price'] * orders['quantity']
    
    # Convert to datetime and create daily sales
    orders['order_date'] = pd.to_datetime(orders['order_date'])
    daily_sales = orders.groupby('order_date')['total_amount'].sum().reset_index()
    daily_sales = daily_sales.sort_values('order_date')
    
    # Simple moving average forecast (7-day window)
    daily_sales['ma_7'] = daily_sales['total_amount'].rolling(window=7).mean()
    daily_sales['ma_30'] = daily_sales['total_amount'].rolling(window=30).mean()
    
    # Generate next 7 days forecast
    last_date = daily_sales['order_date'].max()
    forecast_dates = pd.date_range(start=last_date + timedelta(days=1), periods=7)
    
    # Use last 7-day average as forecast
    forecast_value = daily_sales['ma_7'].iloc[-1]
    
    forecast_df = pd.DataFrame({
        'forecast_date': forecast_dates,
        'forecasted_sales': [forecast_value] * 7,
        'forecast_type': 'moving_average_7d'
    })
    
    # Upload forecast
    processed_bucket = 'saud-data-lake-22xwu8nw'
    csv_buffer = forecast_df.to_csv(index=False)
    s3.put_object(
        Bucket=processed_bucket,
        Key=f'forecasts/sales_forecast_{datetime.now().strftime("%Y%m%d")}.csv',
        Body=csv_buffer
    )
    
    print(f"📈 Sales Forecast Generated: Next 7 days avg ${forecast_value:.2f}/day")
    
    return {'forecast_value': forecast_value, 'forecast_days': 7}

def generate_business_insights(**context):
    """Generate comprehensive business insights report"""
    s3 = boto3.client('s3')
    
    # Collect all analysis results
    insights = {
        'report_date': datetime.now().isoformat(),
        'data_quality': context['task_instance'].xcom_pull(task_ids='extract_and_validate'),
        'customer_segments': context['task_instance'].xcom_pull(task_ids='customer_segmentation'),
        'product_performance': context['task_instance'].xcom_pull(task_ids='product_analysis'),
        'sales_forecast': context['task_instance'].xcom_pull(task_ids='sales_forecasting')
    }
    
    # Create insights summary
    summary = {
        'total_customers_segmented': sum(insights['customer_segments'].values()),
        'top_customer_segment': max(insights['customer_segments'], key=insights['customer_segments'].get),
        'products_analyzed': sum(insights['product_performance'].values()),
        'forecast_generated': insights['sales_forecast']['forecast_days'],
        'data_quality_score': insights['data_quality']['quality_score']
    }
    
    # Upload insights report
    processed_bucket = 'saud-data-lake-22xwu8nw'
    s3.put_object(
        Bucket=processed_bucket,
        Key=f'reports/business_insights_{datetime.now().strftime("%Y%m%d")}.json',
        Body=json.dumps(insights, indent=2)
    )
    
    print("🎯 Business Insights Report Generated:")
    print(f"  📊 Data Quality Score: {summary['data_quality_score']}%")
    print(f"  👥 Customers Segmented: {summary['total_customers_segmented']}")
    print(f"  🏆 Top Segment: {summary['top_customer_segment']}")
    print(f"  📦 Products Analyzed: {summary['products_analyzed']}")
    print(f"  📈 Forecast Period: {summary['forecast_generated']} days")
    
    return summary

# Define tasks
extract_task = PythonOperator(
    task_id='extract_and_validate',
    python_callable=extract_and_validate_data,
    dag=dag
)

segmentation_task = PythonOperator(
    task_id='customer_segmentation',
    python_callable=customer_segmentation_analysis,
    dag=dag
)

product_task = PythonOperator(
    task_id='product_analysis',
    python_callable=product_performance_analysis,
    dag=dag
)

forecast_task = PythonOperator(
    task_id='sales_forecasting',
    python_callable=sales_forecasting,
    dag=dag
)

insights_task = PythonOperator(
    task_id='generate_insights',
    python_callable=generate_business_insights,
    dag=dag
)

# Set task dependencies
extract_task >> [segmentation_task, product_task, forecast_task] >> insights_task