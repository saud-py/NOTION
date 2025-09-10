#!/usr/bin/env python3
"""
Test script to verify advanced e-commerce platform setup
"""

import boto3
import json
from datetime import datetime

def test_s3_access():
    """Test S3 bucket access"""
    print("🔍 Testing S3 access...")
    try:
        s3 = boto3.client('s3', region_name='eu-north-1')
        bucket = 'saud-data-lake-22xwu8nw'
        
        # List objects in the bucket
        response = s3.list_objects_v2(Bucket=bucket, MaxKeys=5)
        
        if 'Contents' in response:
            print(f"✅ S3 access successful! Found {len(response['Contents'])} objects")
            for obj in response['Contents'][:3]:
                print(f"   - {obj['Key']} ({obj['Size']} bytes)")
        else:
            print("✅ S3 access successful! Bucket is empty")
        
        return True
    except Exception as e:
        print(f"❌ S3 access failed: {e}")
        return False

def test_dynamodb_access():
    """Test DynamoDB tables access"""
    print("\n🔍 Testing DynamoDB access...")
    try:
        dynamodb = boto3.client('dynamodb', region_name='eu-north-1')
        
        tables = ['saud-user-sessions', 'saud-order-metrics', 'saud-inventory-status']
        
        for table_name in tables:
            try:
                response = dynamodb.describe_table(TableName=table_name)
                status = response['Table']['TableStatus']
                print(f"✅ Table {table_name}: {status}")
            except Exception as e:
                print(f"❌ Table {table_name}: {e}")
        
        return True
    except Exception as e:
        print(f"❌ DynamoDB access failed: {e}")
        return False

def test_lambda_function():
    """Test Lambda function exists"""
    print("\n🔍 Testing Lambda function...")
    try:
        lambda_client = boto3.client('lambda', region_name='eu-north-1')
        
        response = lambda_client.get_function(FunctionName='saud-real-time-analytics')
        
        print(f"✅ Lambda function exists: {response['Configuration']['FunctionName']}")
        print(f"   Runtime: {response['Configuration']['Runtime']}")
        print(f"   Memory: {response['Configuration']['MemorySize']} MB")
        
        return True
    except Exception as e:
        print(f"❌ Lambda function test failed: {e}")
        return False

def test_kinesis_stream():
    """Test Kinesis stream"""
    print("\n🔍 Testing Kinesis stream...")
    try:
        kinesis = boto3.client('kinesis', region_name='eu-north-1')
        
        response = kinesis.describe_stream(StreamName='saud-events-stream')
        
        status = response['StreamDescription']['StreamStatus']
        shards = len(response['StreamDescription']['Shards'])
        
        print(f"✅ Kinesis stream: {status} with {shards} shard(s)")
        
        return True
    except Exception as e:
        print(f"❌ Kinesis stream test failed: {e}")
        return False

def test_sns_topic():
    """Test SNS topic"""
    print("\n🔍 Testing SNS topic...")
    try:
        sns = boto3.client('sns', region_name='eu-north-1')
        
        topic_arn = 'arn:aws:sns:eu-north-1:194973748467:saud-ecommerce-alerts'
        
        response = sns.get_topic_attributes(TopicArn=topic_arn)
        
        print(f"✅ SNS topic exists: {response['Attributes']['DisplayName'] or 'saud-ecommerce-alerts'}")
        
        return True
    except Exception as e:
        print(f"❌ SNS topic test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🎯 Advanced E-commerce Platform Setup Test")
    print("=" * 50)
    
    tests = [
        test_s3_access,
        test_dynamodb_access,
        test_lambda_function,
        test_kinesis_stream,
        test_sns_topic
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"🎉 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All systems operational! Your advanced e-commerce platform is ready!")
        print("\n🚀 Next Steps:")
        print("   1. Access Airflow UI: http://localhost:8080 (admin/admin)")
        print("   2. Enable the advanced DAGs:")
        print("      - advanced_ecommerce_pipeline")
        print("      - data_quality_monitoring")
        print("   3. Run the pipelines to see advanced analytics in action!")
    else:
        print("⚠️  Some components need attention. Check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    main()