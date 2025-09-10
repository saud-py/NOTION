"""
Orders ETL Job
Processes raw order data and creates clean, enriched datasets
"""

import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import functions as F
from pyspark.sql.types import *

# Get job parameters
args = getResolvedOptions(sys.argv, [
    'JOB_NAME',
    'input_path',
    'output_path',
    'database_name'
])

# Initialize Glue context
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

def clean_orders_data(df):
    """Clean and validate orders data"""
    
    # Remove null order_ids
    df = df.filter(F.col("order_id").isNotNull())
    
    # Convert data types
    df = df.withColumn("quantity", F.col("quantity").cast(IntegerType()))
    df = df.withColumn("price", F.col("price").cast(DecimalType(10, 2)))
    df = df.withColumn("order_date", F.to_timestamp("order_date"))
    
    # Filter out invalid quantities and prices
    df = df.filter((F.col("quantity") > 0) & (F.col("price") > 0))
    
    # Add calculated columns
    df = df.withColumn("total_amount", F.col("quantity") * F.col("price"))
    df = df.withColumn("order_year", F.year("order_date"))
    df = df.withColumn("order_month", F.month("order_date"))
    df = df.withColumn("order_day", F.dayofmonth("order_date"))
    
    return df

def enrich_orders_data(orders_df):
    """Enrich orders with customer and product information"""
    
    # Read customer data
    customers_df = spark.read.option("header", "true").csv("s3://your-data-lake-bucket/raw/customers/")
    
    # Read product data
    products_df = spark.read.option("header", "true").csv("s3://your-data-lake-bucket/raw/products/")
    
    # Join with customer data
    enriched_df = orders_df.join(
        customers_df.select("customer_id", "first_name", "last_name", "city", "state"),
        "customer_id",
        "left"
    )
    
    # Join with product data
    enriched_df = enriched_df.join(
        products_df.select("product_id", "product_name", "category"),
        "product_id",
        "left"
    )
    
    return enriched_df

def main():
    """Main ETL process"""
    
    print(f"Processing orders from: {args['input_path']}")
    print(f"Output path: {args['output_path']}")
    
    # Read raw orders data
    orders_df = spark.read.option("header", "true").csv(args['input_path'])
    
    print(f"Raw orders count: {orders_df.count()}")
    
    # Clean the data
    clean_orders_df = clean_orders_data(orders_df)
    print(f"Clean orders count: {clean_orders_df.count()}")
    
    # Enrich the data
    enriched_orders_df = enrich_orders_data(clean_orders_df)
    print(f"Enriched orders count: {enriched_orders_df.count()}")
    
    # Write processed data to S3 (partitioned by date)
    enriched_orders_df.write \
        .mode("overwrite") \
        .partitionBy("order_year", "order_month", "order_day") \
        .parquet(args['output_path'])
    
    # Create/update Glue table
    orders_dynamic_frame = DynamicFrame.fromDF(enriched_orders_df, glueContext, "orders")
    
    glueContext.write_dynamic_frame.from_catalog(
        frame=orders_dynamic_frame,
        database=args['database_name'],
        table_name="processed_orders",
        transformation_ctx="write_orders"
    )
    
    print("Orders ETL job completed successfully")

if __name__ == "__main__":
    main()

job.commit()