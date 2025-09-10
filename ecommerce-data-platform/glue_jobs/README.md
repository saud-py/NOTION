# AWS Glue ETL Jobs

This directory contains AWS Glue ETL jobs for batch data processing.

## Jobs Overview

### 1. `orders_etl.py`
Processes daily order data:
- Reads raw order files from S3
- Cleans and validates data
- Enriches with customer and product information
- Writes to processed data layer

### 2. `customer_analytics.py`
Generates customer analytics:
- Calculates customer lifetime value
- Segments customers by behavior
- Creates customer summary tables

### 3. `product_analytics.py`
Processes product data:
- Calculates product performance metrics
- Updates inventory levels
- Generates product recommendations

## Data Flow

```
Raw Data (S3) → Glue Job → Processed Data (S3) → Data Catalog
```

## Deployment

1. **Upload scripts to S3**:
   ```bash
   aws s3 cp glue_jobs/ s3://your-glue-scripts-bucket/scripts/ --recursive
   ```

2. **Create Glue jobs**:
   ```bash
   python scripts/deploy_glue_jobs.py
   ```

## Job Configuration

- **Worker Type**: G.1X (4 vCPU, 16 GB memory)
- **Number of Workers**: 2-10 (auto-scaling)
- **Timeout**: 2 hours
- **Max Retries**: 2

## Data Catalog

Glue jobs automatically update the AWS Glue Data Catalog:
- Table schemas
- Partition information
- Data statistics
- Data lineage

## Monitoring

- CloudWatch metrics for job execution
- Glue job bookmarks for incremental processing
- Data quality metrics
- Cost optimization recommendations
