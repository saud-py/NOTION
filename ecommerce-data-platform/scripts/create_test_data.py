#!/usr/bin/env python3

import boto3
import json
from datetime import datetime, timedelta
import random

def create_test_data():
    """Create test data for advanced features"""
    print("🔄 Creating test data for advanced features...")
    
    # Create test events for real-time analytics
    s3 = boto3.client('s3')
    bucket = 'saud-data-lake-22xwu8nw'  # Use the actual bucket name
    
    # Generate sample real-time events
    events = []
    for i in range(100):
        event = {
            'event_type': 'user_activity',
            'customer_id': f'customer_{random.randint(1, 1000)}',
            'activity_type': random.choice(['page_view', 'product_view', 'add_to_cart', 'purchase']),
            'timestamp': (datetime.now() - timedelta(minutes=random.randint(0, 1440))).isoformat(),
            'product_id': f'product_{random.randint(1, 500)}' if random.random() > 0.3 else None,
            'session_id': f'session_{random.randint(1, 200)}'
        }
        events.append(event)
    
    # Upload test events
    try:
        s3.put_object(
            Bucket=bucket,
            Key='real_time_events/test_events.json',
            Body=json.dumps(events, indent=2)
        )
        print("✅ Test events uploaded successfully")
    except Exception as e:
        print(f"❌ Error uploading test events: {e}")
    
    # Generate sample order events
    order_events = []
    for i in range(50):
        order_event = {
            'event_type': 'order_placed',
            'order_id': f'order_{random.randint(1, 2000)}',
            'customer_id': f'customer_{random.randint(1, 1000)}',
            'total_amount': round(random.uniform(10, 2000), 2),
            'quantity': random.randint(1, 5),
            'timestamp': (datetime.now() - timedelta(minutes=random.randint(0, 720))).isoformat()
        }
        order_events.append(order_event)
    
    try:
        s3.put_object(
            Bucket=bucket,
            Key='real_time_events/test_orders.json',
            Body=json.dumps(order_events, indent=2)
        )
        print("✅ Test order events uploaded successfully")
    except Exception as e:
        print(f"❌ Error uploading test order events: {e}")

if __name__ == "__main__":
    create_test_data()