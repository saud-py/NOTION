from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
import boto3
import pandas as pd
import json
import numpy as np
from typing import Dict, List, Any

# Default arguments
default_args = {
    'owner': 'data-quality-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5)
}

# Create DAG
dag = DAG(
    'data_quality_monitoring',
    default_args=default_args,
    description='Data Quality Monitoring and Validation Pipeline',
    schedule_interval='@hourly',
    catchup=False,
    tags=['data-quality', 'monitoring', 'validation']
)

class DataQualityChecker:
    """Comprehensive data quality checking class"""
    
    def __init__(self):
        self.s3 = boto3.client('s3')
        self.raw_bucket = 'saud-data-lake-22xwu8nw'
        self.processed_bucket = 'saud-data-lake-22xwu8nw'
        
    def check_data_freshness(self, file_path: str, max_age_hours: int = 24) -> Dict[str, Any]:
        """Check if data is fresh enough"""
        try:
            response = self.s3.head_object(Bucket=self.raw_bucket, Key=file_path)
            last_modified = response['LastModified']
            age_hours = (datetime.now(last_modified.tzinfo) - last_modified).total_seconds() / 3600
            
            return {
                'file': file_path,
                'last_modified': last_modified.isoformat(),
                'age_hours': age_hours,
                'is_fresh': age_hours <= max_age_hours,
                'status': 'PASS' if age_hours <= max_age_hours else 'FAIL'
            }
        except Exception as e:
            return {
                'file': file_path,
                'error': str(e),
                'status': 'ERROR'
            }
    
    def check_data_completeness(self, df: pd.DataFrame, required_columns: List[str]) -> Dict[str, Any]:
        """Check data completeness"""
        results = {
            'total_records': len(df),
            'column_checks': {},
            'overall_completeness': 0,
            'status': 'PASS'
        }
        
        for col in required_columns:
            if col in df.columns:
                null_count = df[col].isnull().sum()
                completeness = (len(df) - null_count) / len(df) * 100
                
                results['column_checks'][col] = {
                    'null_count': int(null_count),
                    'completeness_pct': round(completeness, 2),
                    'status': 'PASS' if completeness >= 95 else 'FAIL'
                }
            else:
                results['column_checks'][col] = {
                    'status': 'MISSING_COLUMN'
                }
                results['status'] = 'FAIL'
        
        # Calculate overall completeness
        valid_checks = [check for check in results['column_checks'].values() 
                       if 'completeness_pct' in check]
        if valid_checks:
            results['overall_completeness'] = round(
                sum(check['completeness_pct'] for check in valid_checks) / len(valid_checks), 2
            )
        
        return results
    
    def check_data_validity(self, df: pd.DataFrame, validation_rules: Dict[str, Any]) -> Dict[str, Any]:
        """Check data validity based on business rules"""
        results = {
            'validation_checks': {},
            'status': 'PASS'
        }
        
        for rule_name, rule_config in validation_rules.items():
            try:
                column = rule_config['column']
                rule_type = rule_config['type']
                
                if column not in df.columns:
                    results['validation_checks'][rule_name] = {
                        'status': 'MISSING_COLUMN'
                    }
                    results['status'] = 'FAIL'
                    continue
                
                if rule_type == 'range':
                    min_val = rule_config['min']
                    max_val = rule_config['max']
                    valid_count = df[(df[column] >= min_val) & (df[column] <= max_val)].shape[0]
                    
                elif rule_type == 'format':
                    pattern = rule_config['pattern']
                    valid_count = df[df[column].astype(str).str.match(pattern, na=False)].shape[0]
                    
                elif rule_type == 'unique':
                    valid_count = len(df) - df[column].duplicated().sum()
                    
                elif rule_type == 'not_null':
                    valid_count = df[column].notna().sum()
                
                else:
                    valid_count = len(df)  # Default to all valid
                
                validity_pct = (valid_count / len(df)) * 100
                
                results['validation_checks'][rule_name] = {
                    'valid_count': int(valid_count),
                    'total_count': len(df),
                    'validity_pct': round(validity_pct, 2),
                    'status': 'PASS' if validity_pct >= 90 else 'FAIL'
                }
                
                if validity_pct < 90:
                    results['status'] = 'FAIL'
                    
            except Exception as e:
                results['validation_checks'][rule_name] = {
                    'error': str(e),
                    'status': 'ERROR'
                }
                results['status'] = 'FAIL'
        
        return results
    
    def check_data_consistency(self, datasets: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Check data consistency across datasets"""
        results = {
            'consistency_checks': {},
            'status': 'PASS'
        }
        
        # Check referential integrity
        if 'orders' in datasets and 'customers' in datasets:
            orders_customers = set(datasets['orders']['customer_id'].unique())
            valid_customers = set(datasets['customers']['customer_id'].unique())
            invalid_customers = orders_customers - valid_customers
            
            results['consistency_checks']['customer_referential_integrity'] = {
                'invalid_customer_ids': len(invalid_customers),
                'total_order_customers': len(orders_customers),
                'integrity_pct': round((1 - len(invalid_customers) / len(orders_customers)) * 100, 2),
                'status': 'PASS' if len(invalid_customers) == 0 else 'FAIL'
            }
            
            if len(invalid_customers) > 0:
                results['status'] = 'FAIL'
        
        # Check data volume consistency
        if 'orders' in datasets and 'events' in datasets:
            orders_count = len(datasets['orders'])
            events_count = len(datasets['events'])
            
            # Expect more events than orders (reasonable assumption)
            ratio = events_count / orders_count if orders_count > 0 else 0
            
            results['consistency_checks']['volume_consistency'] = {
                'orders_count': orders_count,
                'events_count': events_count,
                'events_to_orders_ratio': round(ratio, 2),
                'status': 'PASS' if ratio >= 1.0 else 'WARN'
            }
        
        return results

def run_data_quality_checks(**context):
    """Main data quality checking function"""
    checker = DataQualityChecker()
    
    # Files to check
    files_to_check = [
        'raw/customers.csv',
        'raw/products.csv', 
        'raw/orders.csv',
        'raw/events.json'
    ]
    
    # Data quality report
    quality_report = {
        'timestamp': datetime.now().isoformat(),
        'freshness_checks': {},
        'completeness_checks': {},
        'validity_checks': {},
        'consistency_checks': {},
        'overall_status': 'PASS'
    }
    
    # Load datasets
    datasets = {}
    
    for file_path in files_to_check:
        file_name = file_path.split('/')[-1].replace('.csv', '')
        
        # Freshness check
        freshness_result = checker.check_data_freshness(file_path)
        quality_report['freshness_checks'][file_name] = freshness_result
        
        if freshness_result['status'] != 'PASS':
            quality_report['overall_status'] = 'FAIL'
            continue
        
        # Load data for further checks
        try:
            obj = checker.s3.get_object(Bucket=checker.raw_bucket, Key=file_path)
            df = pd.read_csv(obj['Body'])
            datasets[file_name] = df
            
            # Define validation rules for each dataset
            validation_rules = get_validation_rules(file_name)
            required_columns = get_required_columns(file_name)
            
            # Completeness check
            completeness_result = checker.check_data_completeness(df, required_columns)
            quality_report['completeness_checks'][file_name] = completeness_result
            
            # Validity check
            validity_result = checker.check_data_validity(df, validation_rules)
            quality_report['validity_checks'][file_name] = validity_result
            
            # Update overall status
            if completeness_result['status'] != 'PASS' or validity_result['status'] != 'PASS':
                quality_report['overall_status'] = 'FAIL'
                
        except Exception as e:
            quality_report['completeness_checks'][file_name] = {'error': str(e), 'status': 'ERROR'}
            quality_report['validity_checks'][file_name] = {'error': str(e), 'status': 'ERROR'}
            quality_report['overall_status'] = 'FAIL'
    
    # Consistency checks across datasets
    if len(datasets) > 1:
        consistency_result = checker.check_data_consistency(datasets)
        quality_report['consistency_checks'] = consistency_result
        
        if consistency_result['status'] != 'PASS':
            quality_report['overall_status'] = 'FAIL'
    
    # Save quality report
    report_key = f'quality_reports/data_quality_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    checker.s3.put_object(
        Bucket=checker.processed_bucket,
        Key=report_key,
        Body=json.dumps(quality_report, indent=2)
    )
    
    # Print summary
    print("🔍 Data Quality Check Results:")
    print(f"  Overall Status: {quality_report['overall_status']}")
    
    for check_type in ['freshness_checks', 'completeness_checks', 'validity_checks']:
        failed_checks = [name for name, result in quality_report[check_type].items() 
                        if result.get('status') == 'FAIL']
        if failed_checks:
            print(f"  ❌ {check_type}: {len(failed_checks)} failures - {failed_checks}")
        else:
            print(f"  ✅ {check_type}: All passed")
    
    # Raise exception if critical failures
    if quality_report['overall_status'] == 'FAIL':
        critical_failures = []
        for check_type, checks in quality_report.items():
            if isinstance(checks, dict):
                for name, result in checks.items():
                    if result.get('status') == 'FAIL':
                        critical_failures.append(f"{check_type}.{name}")
        
        if critical_failures:
            raise ValueError(f"Critical data quality failures detected: {critical_failures}")
    
    return quality_report

def get_required_columns(dataset_name: str) -> List[str]:
    """Get required columns for each dataset"""
    column_requirements = {
        'customers': ['customer_id', 'email', 'first_name', 'last_name'],
        'products': ['product_id', 'name', 'price', 'category'],
        'orders': ['order_id', 'customer_id', 'product_id', 'total_amount', 'order_date'],
        'events': ['event_id', 'customer_id', 'event_type', 'timestamp']
    }
    return column_requirements.get(dataset_name, [])

def get_validation_rules(dataset_name: str) -> Dict[str, Any]:
    """Get validation rules for each dataset"""
    validation_rules = {
        'customers': {
            'email_format': {
                'column': 'email',
                'type': 'format',
                'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            },
            'customer_id_unique': {
                'column': 'customer_id',
                'type': 'unique'
            }
        },
        'products': {
            'price_range': {
                'column': 'price',
                'type': 'range',
                'min': 0,
                'max': 10000
            },
            'product_id_unique': {
                'column': 'product_id',
                'type': 'unique'
            }
        },
        'orders': {
            'amount_range': {
                'column': 'total_amount',
                'type': 'range',
                'min': 0,
                'max': 50000
            },
            'order_id_unique': {
                'column': 'order_id',
                'type': 'unique'
            }
        },
        'events': {
            'event_id_unique': {
                'column': 'event_id',
                'type': 'unique'
            }
        }
    }
    return validation_rules.get(dataset_name, {})

def generate_quality_dashboard(**context):
    """Generate data quality dashboard metrics"""
    quality_report = context['task_instance'].xcom_pull(task_ids='data_quality_checks')
    
    # Create dashboard metrics
    dashboard_metrics = {
        'timestamp': datetime.now().isoformat(),
        'overall_health_score': calculate_health_score(quality_report),
        'data_freshness_score': calculate_freshness_score(quality_report),
        'data_completeness_score': calculate_completeness_score(quality_report),
        'data_validity_score': calculate_validity_score(quality_report),
        'alerts': generate_quality_alerts(quality_report)
    }
    
    # Save dashboard data
    s3 = boto3.client('s3')
    dashboard_key = f'dashboards/quality_dashboard_{datetime.now().strftime("%Y%m%d")}.json'
    s3.put_object(
        Bucket='saud-data-lake-22xwu8nw',
        Key=dashboard_key,
        Body=json.dumps(dashboard_metrics, indent=2)
    )
    
    print("📊 Data Quality Dashboard Generated:")
    print(f"  🎯 Overall Health Score: {dashboard_metrics['overall_health_score']}/100")
    print(f"  🕐 Freshness Score: {dashboard_metrics['data_freshness_score']}/100")
    print(f"  📋 Completeness Score: {dashboard_metrics['data_completeness_score']}/100")
    print(f"  ✅ Validity Score: {dashboard_metrics['data_validity_score']}/100")
    print(f"  🚨 Active Alerts: {len(dashboard_metrics['alerts'])}")
    
    return dashboard_metrics

def calculate_health_score(quality_report: Dict[str, Any]) -> int:
    """Calculate overall data health score"""
    if quality_report['overall_status'] == 'PASS':
        return 100
    else:
        # Calculate based on individual check results
        scores = []
        
        # Freshness score
        freshness_passes = sum(1 for result in quality_report['freshness_checks'].values() 
                             if result.get('status') == 'PASS')
        freshness_total = len(quality_report['freshness_checks'])
        if freshness_total > 0:
            scores.append((freshness_passes / freshness_total) * 100)
        
        # Completeness score
        completeness_scores = []
        for result in quality_report['completeness_checks'].values():
            if 'overall_completeness' in result:
                completeness_scores.append(result['overall_completeness'])
        if completeness_scores:
            scores.append(sum(completeness_scores) / len(completeness_scores))
        
        return int(sum(scores) / len(scores)) if scores else 0

def calculate_freshness_score(quality_report: Dict[str, Any]) -> int:
    """Calculate data freshness score"""
    passes = sum(1 for result in quality_report['freshness_checks'].values() 
                if result.get('status') == 'PASS')
    total = len(quality_report['freshness_checks'])
    return int((passes / total) * 100) if total > 0 else 0

def calculate_completeness_score(quality_report: Dict[str, Any]) -> int:
    """Calculate data completeness score"""
    scores = []
    for result in quality_report['completeness_checks'].values():
        if 'overall_completeness' in result:
            scores.append(result['overall_completeness'])
    return int(sum(scores) / len(scores)) if scores else 0

def calculate_validity_score(quality_report: Dict[str, Any]) -> int:
    """Calculate data validity score"""
    all_validity_scores = []
    for dataset_results in quality_report['validity_checks'].values():
        if 'validation_checks' in dataset_results:
            for check_result in dataset_results['validation_checks'].values():
                if 'validity_pct' in check_result:
                    all_validity_scores.append(check_result['validity_pct'])
    
    return int(sum(all_validity_scores) / len(all_validity_scores)) if all_validity_scores else 0

def generate_quality_alerts(quality_report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Generate quality alerts based on failures"""
    alerts = []
    
    # Check for failures in each category
    for check_type, checks in quality_report.items():
        if isinstance(checks, dict) and check_type.endswith('_checks'):
            for dataset_name, result in checks.items():
                if result.get('status') == 'FAIL':
                    alerts.append({
                        'type': check_type,
                        'dataset': dataset_name,
                        'severity': 'HIGH',
                        'message': f"Data quality failure in {dataset_name} - {check_type}",
                        'timestamp': datetime.now().isoformat()
                    })
    
    return alerts

# Define tasks
quality_check_task = PythonOperator(
    task_id='data_quality_checks',
    python_callable=run_data_quality_checks,
    dag=dag
)

dashboard_task = PythonOperator(
    task_id='generate_quality_dashboard',
    python_callable=generate_quality_dashboard,
    dag=dag
)

# Set task dependencies
quality_check_task >> dashboard_task