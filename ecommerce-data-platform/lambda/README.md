# AWS Lambda Functions

This directory contains serverless functions for real-time data processing.

## Functions Overview

### 1. `stream_processor/`
Processes real-time events:
- Handles user interactions (clicks, purchases)
- Validates and enriches event data
- Writes to S3 and triggers downstream processing

### 2. `data_validator/`
Real-time data validation:
- Schema validation for incoming data
- Data quality checks
- Error handling and alerting

### 3. `notification_handler/`
Sends notifications:
- Pipeline completion alerts
- Data quality issue notifications
- System health monitoring

## Deployment

1. **Package functions**:
   ```bash
   cd lambda/stream_processor
   zip -r stream_processor.zip .
   ```

2. **Deploy using AWS CLI**:
   ```bash
   aws lambda create-function \
     --function-name ecommerce-stream-processor \
     --runtime python3.11 \
     --role arn:aws:iam::account:role/lambda-role \
     --handler lambda_function.lambda_handler \
     --zip-file fileb://stream_processor.zip
   ```

3. **Or use deployment script**:
   ```bash
   ./deploy.sh
   ```

## Event Sources

### S3 Events
- Trigger on new file uploads
- Process data files automatically
- Update data catalog

### API Gateway
- REST API endpoints
- Real-time data ingestion
- Authentication and rate limiting

### CloudWatch Events
- Scheduled executions
- System monitoring
- Automated maintenance

## Configuration

### Environment Variables
```bash
DATA_LAKE_BUCKET=your-data-lake-bucket
GLUE_DATABASE=ecommerce_database
SNS_TOPIC_ARN=arn:aws:sns:region:account:alerts
```

### Memory and Timeout
- **Memory**: 512 MB - 1 GB
- **Timeout**: 5 minutes
- **Concurrent Executions**: 100

## Monitoring

- CloudWatch Logs for debugging
- X-Ray tracing for performance
- Custom metrics for business logic
- Alarms for error rates and latency
