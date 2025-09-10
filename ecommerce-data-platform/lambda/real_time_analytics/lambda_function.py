import json
import boto3
import pandas as pd
from datetime import datetime, timedelta
import os

# Initialize AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

# Configuration
PROCESSED_BUCKET = 'saud-ecommerce-processed-data'
ALERTS_TOPIC_ARN = os.environ.get('ALERTS_TOPIC_ARN', '')

def lambda_handler(event, context):
    """
    Real-time analytics processor for e-commerce events
    Processes streaming events and generates real-time insights
    """
    
    try:
        # Parse the incoming event
        if 'Records' in event:
            # Handle S3 trigger
            for record in event['Records']:
                if record['eventSource'] == 'aws:s3':
                    process_s3_event(record)
        else:
            # Handle direct invocation with event data
            process_direct_event(event)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Real-time analytics processed successfully',
                'timestamp': datetime.now().isoformat()
            })
        }
        
    except Exception as e:
        print(f"Error processing event: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
        }

def process_s3_event(record):
    """Process S3 event trigger"""
    bucket = record['s3']['bucket']['name']
    key = record['s3']['object']['key']
    
    print(f"Processing S3 event: {bucket}/{key}")
    
    # Download and process the file
    try:
        obj = s3.get_object(Bucket=bucket, Key=key)
        data = json.loads(obj['Body'].read())
        
        # Process based on event type
        if 'events' in key.lower():
            process_user_events(data)
        elif 'orders' in key.lower():
            process_order_events(data)
        
    except Exception as e:
        print(f"Error processing S3 file {key}: {str(e)}")

def process_direct_event(event_data):
    """Process direct event invocation"""
    event_type = event_data.get('event_type', 'unknown')
    
    if event_type == 'user_activity':
        process_user_activity(event_data)
    elif event_type == 'order_placed':
        process_order_placed(event_data)
    elif event_type == 'inventory_check':
        process_inventory_check(event_data)
    else:
        print(f"Unknown event type: {event_type}")

def process_user_activity(event_data):
    """Process real-time user activity events"""
    customer_id = event_data.get('customer_id')
    activity_type = event_data.get('activity_type')
    timestamp = event_data.get('timestamp', datetime.now().isoformat())
    
    # Real-time user behavior analysis
    user_session = {
        'customer_id': customer_id,
        'activity_type': activity_type,
        'timestamp': timestamp,
        'session_score': calculate_engagement_score(event_data)
    }
    
    # Store in DynamoDB for real-time access
    try:
        table = dynamodb.Table('saud-user-sessions')
        table.put_item(Item=user_session)
        print(f"User activity stored: {customer_id} - {activity_type}")
    except Exception as e:
        print(f"Error storing user session: {str(e)}")
    
    # Check for high-value customer activity
    if user_session['session_score'] > 80:
        send_alert(f"High-value customer activity detected: {customer_id}")

def process_order_placed(event_data):
    """Process real-time order events"""
    order_id = event_data.get('order_id')
    customer_id = event_data.get('customer_id')
    total_amount = float(event_data.get('total_amount', 0))
    
    # Real-time order analysis
    order_metrics = {
        'order_id': order_id,
        'customer_id': customer_id,
        'total_amount': total_amount,
        'timestamp': datetime.now().isoformat(),
        'risk_score': calculate_fraud_risk(event_data)
    }
    
    # Store real-time metrics
    try:
        table = dynamodb.Table('saud-order-metrics')
        table.put_item(Item=order_metrics)
        print(f"Order metrics stored: {order_id}")
    except Exception as e:
        print(f"Error storing order metrics: {str(e)}")
    
    # Fraud detection alert
    if order_metrics['risk_score'] > 70:
        send_alert(f"Potential fraud detected: Order {order_id}, Risk Score: {order_metrics['risk_score']}")
    
    # High-value order alert
    if total_amount > 1000:
        send_alert(f"High-value order placed: ${total_amount} by customer {customer_id}")

def process_inventory_check(event_data):
    """Process inventory level checks"""
    product_id = event_data.get('product_id')
    current_stock = int(event_data.get('current_stock', 0))
    reorder_level = int(event_data.get('reorder_level', 10))
    
    # Low stock alert
    if current_stock <= reorder_level:
        send_alert(f"Low stock alert: Product {product_id} has {current_stock} units remaining")
    
    # Update real-time inventory metrics
    inventory_update = {
        'product_id': product_id,
        'current_stock': current_stock,
        'last_updated': datetime.now().isoformat(),
        'status': 'low_stock' if current_stock <= reorder_level else 'normal'
    }
    
    try:
        table = dynamodb.Table('saud-inventory-status')
        table.put_item(Item=inventory_update)
        print(f"Inventory updated: {product_id} - {current_stock} units")
    except Exception as e:
        print(f"Error updating inventory: {str(e)}")

def calculate_engagement_score(event_data):
    """Calculate user engagement score based on activity"""
    base_score = 50
    activity_type = event_data.get('activity_type', '')
    
    # Activity type scoring
    activity_scores = {
        'page_view': 5,
        'product_view': 10,
        'add_to_cart': 20,
        'purchase': 50,
        'review': 15,
        'share': 10
    }
    
    score = base_score + activity_scores.get(activity_type, 0)
    
    # Time-based scoring (recent activity gets higher score)
    timestamp = event_data.get('timestamp')
    if timestamp:
        event_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        time_diff = datetime.now() - event_time.replace(tzinfo=None)
        if time_diff < timedelta(minutes=5):
            score += 20
        elif time_diff < timedelta(hours=1):
            score += 10
    
    return min(score, 100)  # Cap at 100

def calculate_fraud_risk(event_data):
    """Calculate fraud risk score for orders"""
    risk_score = 0
    
    # Amount-based risk
    total_amount = float(event_data.get('total_amount', 0))
    if total_amount > 2000:
        risk_score += 30
    elif total_amount > 1000:
        risk_score += 15
    
    # Quantity-based risk
    quantity = int(event_data.get('quantity', 1))
    if quantity > 10:
        risk_score += 20
    
    # Time-based risk (orders at unusual hours)
    current_hour = datetime.now().hour
    if current_hour < 6 or current_hour > 23:
        risk_score += 15
    
    # Customer history risk (simplified)
    customer_id = event_data.get('customer_id')
    if customer_id and len(customer_id) < 5:  # Suspicious customer ID
        risk_score += 25
    
    return min(risk_score, 100)  # Cap at 100

def send_alert(message):
    """Send alert via SNS"""
    if not ALERTS_TOPIC_ARN:
        print(f"Alert (no SNS configured): {message}")
        return
    
    try:
        sns.publish(
            TopicArn=ALERTS_TOPIC_ARN,
            Message=message,
            Subject='E-commerce Real-time Alert'
        )
        print(f"Alert sent: {message}")
    except Exception as e:
        print(f"Error sending alert: {str(e)}")

def process_user_events(events_data):
    """Process batch of user events"""
    if isinstance(events_data, list):
        for event in events_data:
            process_user_activity(event)
    else:
        process_user_activity(events_data)

def process_order_events(orders_data):
    """Process batch of order events"""
    if isinstance(orders_data, list):
        for order in orders_data:
            process_order_placed(order)
    else:
        process_order_placed(orders_data)