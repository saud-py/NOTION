# Airflow DAGs

This directory contains Apache Airflow DAGs for orchestrating the e-commerce data pipeline.

## DAGs Overview

### 1. `ecommerce_batch_pipeline.py`
Main batch processing pipeline that runs daily:
- Triggers Glue jobs for data processing
- Validates data quality
- Updates data catalog
- Sends notifications

### 2. `data_quality_check.py`
Data quality validation pipeline:
- Checks for missing values
- Validates data types
- Ensures referential integrity
- Generates quality reports

## Setup Instructions

1. **Configure Airflow Variables**:
   ```bash
   # Set AWS connection
   airflow connections add 'aws_default' \
     --conn-type 'aws' \
     --conn-extra '{"region_name": "us-east-1"}'
   
   # Set S3 bucket variables
   airflow variables set DATA_LAKE_BUCKET "your-data-lake-bucket"
   airflow variables set GLUE_SCRIPTS_BUCKET "your-glue-scripts-bucket"
   ```

2. **Deploy DAGs**:
   - DAGs are automatically loaded when placed in this directory
   - Airflow will detect changes and reload DAGs

## DAG Configuration

Each DAG includes:
- **Schedule**: Daily at 2 AM UTC
- **Retries**: 3 attempts with exponential backoff
- **SLA**: 4 hours for completion
- **Notifications**: Email alerts on failure

## Monitoring

- Access Airflow UI at http://localhost:8080
- Monitor DAG runs and task status
- View logs for debugging
- Set up alerts for failures
