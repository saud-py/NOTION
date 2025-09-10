# Spark Jobs

This directory contains Apache Spark jobs for large-scale data processing.

## Jobs Overview

### 1. `batch_aggregations.py`
Daily batch aggregations:
- Customer order summaries
- Product sales analytics
- Revenue calculations by region/category

### 2. `ml_feature_engineering.py`
Machine learning feature preparation:
- Customer behavior features
- Product recommendation features
- Churn prediction features

### 3. `data_quality_validation.py`
Data quality checks using Spark:
- Schema validation
- Data profiling
- Anomaly detection

## Local Development

1. **Install PySpark**:
   ```bash
   pip install pyspark==3.5.0
   ```

2. **Run locally**:
   ```bash
   spark-submit --master local[*] spark_jobs/batch_aggregations.py
   ```

## AWS EMR Deployment

1. **Create EMR cluster**:
   ```bash
   aws emr create-cluster \
     --name "ecommerce-spark-cluster" \
     --release-label emr-6.15.0 \
     --applications Name=Spark \
     --instance-type m5.xlarge \
     --instance-count 3 \
     --service-role EMR_DefaultRole \
     --ec2-attributes InstanceProfile=EMR_EC2_DefaultRole
   ```

2. **Submit job**:
   ```bash
   aws emr add-steps \
     --cluster-id j-XXXXXXXXXX \
     --steps Type=Spark,Name="Batch Aggregations",ActionOnFailure=CONTINUE,Args=[--deploy-mode,cluster,s3://your-bucket/spark_jobs/batch_aggregations.py]
   ```

## Performance Optimization

- **Partitioning**: Data partitioned by date
- **Caching**: Frequently accessed DataFrames cached
- **Broadcast Joins**: Small lookup tables broadcasted
- **Dynamic Allocation**: Auto-scaling based on workload

## Configuration

```python
spark_config = {
    "spark.sql.adaptive.enabled": "true",
    "spark.sql.adaptive.coalescePartitions.enabled": "true",
    "spark.serializer": "org.apache.spark.serializer.KryoSerializer",
    "spark.sql.parquet.compression.codec": "snappy"
}
```
