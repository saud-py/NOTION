"""
Stream Processor Lambda Function
Processes real-time e-commerce events
"""

import json
import boto3
import os
from datetime import datetime
import uuid

# Initialize AWS clients
s3 = boto3.client('s3')
sns = boto3.client('sns')

# Environment variables
DATA_LAKE_BUCKET = os.environ['DATA_LAKE_BUCKET']
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')

def validate_event(event_data):
    """Validate incoming event data"""
    required_fields = ['event_id', 'customer_id', 'event_type', 'timestamp']
    
    for field in required_fields:
        if field not in event_data:
            raise ValueError(f"Missing required field: {field}")
    
    # Validate event types
    valid_event_types = ['page_view', 'add_to_cart', 'purchase', 'remove_from_cart']
    if event_data['event_type'] not in valid_event_types:
        raise ValueError(f"Invalid event type: {event_data['event_type']}")
    
    return True

def enrich_event(event_data):
    """Enrich event with additional metadata"""
    event_data['processed_timestamp'] = datetime.utcnow().isoformat()
    event_data['processing_id'] = str(uuid.uuid4())
    
    # Add derived fields
    if 'timestamp' in event_data:
        event_timestamp = datetime.fromisoformat(event_data['timestamp'].replace('Z', '+00:00'))
        event_data['event_date'] = event_timestamp.strftime('%Y-%m-%d')
        event_data['event_hour'] = event_timestamp.hour
    
    return event_data

def write_to_s3(event_data):
    """Write processed event to S3"""
    event_date = event_data.get('event_date', datetime.utcnow().strftime('%Y-%m-%d'))
    event_hour = event_data.get('event_hour', datetime.utcnow().hour)
    
    # S3 key with partitioning
    s3_key = f"streaming/events/date={event_date}/hour={event_hour:02d}/{event_data['processing_id']}.json"
    
    try:
        s3.put_object(
            Bucket=DATA_LAKE_BUCKET,
            Key=s3_key,
            Body=json.dumps(event_data),
            ContentType='application/json'
        )
        print(f"Event written to S3: {s3_key}")
        return True
    except Exception as e:
        print(f"Error writing to S3: {str(e)}")
        return False

def send_alert(message, subject="Stream Processing Alert"):
    """Send alert via SNS"""
    if SNS_TOPIC_ARN:
        try:
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Message=message,
                Subject=subject
            )
        except Exception as e:
            print(f"Error sending SNS alert: {str(e)}")

def lambda_handler(event, context):
    """Main Lambda handler"""
    
    print(f"Received event: {json.dumps(event)}")
    
    try:
        # Handle different event sources
        if 'Records' in event:
            # S3 event
            for record in event['Records']:
                if record['eventSource'] == 'aws:s3':
                    bucket = record['s3']['bucket']['name']
                    key = record['s3']['object']['key']
                    print(f"Processing S3 object: s3://{bucket}/{key}")
                    
                    # Process the file (implementation depends on file type)
                    # This is a placeholder for file processing logic
                    
        elif 'body' in event:
            # API Gateway event
            event_data = json.loads(event['body'])
            
            # Validate event
            validate_event(event_data)
            
            # Enrich event
            enriched_event = enrich_event(event_data)
            
            # Write to S3
            success = write_to_s3(enriched_event)
            
            if success:
                return {
                    'statusCode': 200,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({
                        'message': 'Event processed successfully',
                        'processing_id': enriched_event['processing_id']
                    })
                }
            else:
                raise Exception("Failed to write event to S3")
                
        else:
            # Direct invocation
            event_data = event
            
            # Validate event
            validate_event(event_data)
            
            # Enrich event
            enriched_event = enrich_event(event_data)
            
            # Write to S3
            success = write_to_s3(enriched_event)
            
            return {
                'statusCode': 200 if success else 500,
                'processing_id': enriched_event['processing_id'],
                'success': success
            }
            
    except ValueError as e:
        error_msg = f"Validation error: {str(e)}"
        print(error_msg)
        send_alert(error_msg, "Data Validation Error")
        
        return {
            'statusCode': 400,
            'body': json.dumps({'error': error_msg})
        }
        
    except Exception as e:
        error_msg = f"Processing error: {str(e)}"
        print(error_msg)
        send_alert(error_msg, "Stream Processing Error")
        
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Internal server error'})
        }