# Getting Started Guide

This guide will walk you through setting up the complete E-commerce Data Platform from scratch on your Mac.

## 🎯 What You'll Build

A complete data platform that:
- Processes e-commerce data (orders, customers, products)
- Handles both batch and real-time data processing
- Uses AWS services for scalability
- Provides orchestration with Apache Airflow
- Includes monitoring and alerting

## 📋 Prerequisites

### 1. AWS Account
- Active AWS account with billing enabled
- IAM user with appropriate permissions (or use root account for learning)

### 2. macOS Setup
Your Mac should have:
- macOS 10.15+ (Catalina or later)
- At least 8GB RAM (16GB recommended)
- 10GB free disk space

## 🚀 Quick Start (Automated Setup)

The fastest way to get started:

```bash
# Clone or navigate to your project directory
cd ecommerce-data-platform

# Run the automated setup script
./scripts/setup_project.sh
```

This script will:
1. Check all prerequisites
2. Set up Python environment
3. Verify AWS configuration
4. Generate sample data
5. Create AWS infrastructure
6. Upload data to S3
7. Start Airflow

## 📖 Manual Setup (Step by Step)

If you prefer to understand each step:

### Step 1: Install Prerequisites

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install required tools
brew install python@3.11 awscli terraform
brew install --cask docker

# Start Docker Desktop
open -a Docker
```

### Step 2: Configure AWS

```bash
# Configure AWS CLI with your credentials
aws configure

# Enter when prompted:
# AWS Access Key ID: [Your Access Key]
# AWS Secret Access Key: [Your Secret Key]
# Default region name: eu-north-1
# Default output format: json

# Verify configuration
aws sts get-caller-identity
```

### Step 3: Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### Step 4: Generate Sample Data

```bash
# Generate sample e-commerce data
python scripts/generate_sample_data.py

# This creates:
# - data/customers.csv (1,000 customers)
# - data/products.csv (500 products)
# - data/orders.csv (2,000 orders)
# - data/events.json (5,000 events)
```

### Step 5: Create AWS Infrastructure

```bash
# Navigate to terraform directory
cd terraform

# Initialize Terraform
terraform init

# Review the infrastructure plan
terraform plan

# Create AWS resources
terraform apply

# Note the output values (S3 bucket names, IAM roles)
```

### Step 6: Upload Data to S3

```bash
# Get bucket name from Terraform output
DATA_LAKE_BUCKET=$(terraform output -raw data_lake_bucket)

# Upload sample data
aws s3 sync ../data/ s3://$DATA_LAKE_BUCKET/raw/ --exclude "README.md"

# Verify upload
aws s3 ls s3://$DATA_LAKE_BUCKET/raw/ --recursive
```

### Step 7: Deploy Glue Jobs

```bash
# Get Glue scripts bucket
GLUE_SCRIPTS_BUCKET=$(terraform output -raw glue_scripts_bucket)

# Upload Glue scripts
aws s3 cp ../glue_jobs/ s3://$GLUE_SCRIPTS_BUCKET/scripts/ --recursive

# Create Glue jobs (you'll need to do this via AWS Console or CLI)
```

### Step 8: Start Airflow

```bash
# Return to project root
cd ..

# Create required directories
mkdir -p logs plugins

# Set Airflow user ID
export AIRFLOW_UID=50000

# Build and start Airflow
docker-compose up -d

# Wait for services to start (about 2-3 minutes)
# Access Airflow at http://localhost:8080
# Username: admin, Password: admin
```

### Step 9: Configure Airflow Variables

```bash
# Set required Airflow variables
docker-compose exec airflow-webserver airflow variables set DATA_LAKE_BUCKET $DATA_LAKE_BUCKET
docker-compose exec airflow-webserver airflow variables set GLUE_SCRIPTS_BUCKET $GLUE_SCRIPTS_BUCKET
```

## 🎮 Testing the Pipeline

### 1. Access Airflow UI
- Open http://localhost:8080
- Login with admin/admin
- You should see the `ecommerce_batch_pipeline` DAG

### 2. Trigger the Pipeline
- Click on the DAG name
- Click the "Play" button to trigger a manual run
- Monitor the task execution

### 3. Check Results
```bash
# List processed data
aws s3 ls s3://$DATA_LAKE_BUCKET/processed/ --recursive

# Check analytics data
aws s3 ls s3://$DATA_LAKE_BUCKET/analytics/ --recursive
```

## 🔧 Troubleshooting

### Common Issues

**1. AWS Permissions Error**
```bash
# Check your AWS identity
aws sts get-caller-identity

# Ensure your user has the necessary permissions
```

**2. Docker Issues**
```bash
# Restart Docker Desktop
# Check Docker is running
docker ps

# Rebuild Airflow if needed
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

**3. Terraform Errors**
```bash
# Check AWS credentials
aws configure list

# Destroy and recreate if needed
terraform destroy
terraform apply
```

**4. Airflow Not Starting**
```bash
# Check logs
docker-compose logs airflow-webserver

# Reset Airflow database
docker-compose down -v
docker-compose up -d
```

## 📊 What's Next?

After successful setup:

1. **Explore the Data**: Check the processed data in S3
2. **Customize DAGs**: Modify the Airflow DAGs for your needs
3. **Add Monitoring**: Set up CloudWatch alerts
4. **Create Dashboards**: Use AWS QuickSight for visualization
5. **Scale Up**: Add more Glue jobs and Lambda functions

## 🛑 Cleanup

To avoid AWS charges:

```bash
# Stop Airflow
docker-compose down

# Destroy AWS infrastructure
cd terraform
terraform destroy

# Deactivate Python environment
deactivate
```

## 📚 Learning Resources

- [AWS Glue Documentation](https://docs.aws.amazon.com/glue/)
- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)

## 🆘 Getting Help

If you encounter issues:
1. Check the troubleshooting section above
2. Review AWS CloudWatch logs
3. Check Airflow logs in the UI
4. Verify your AWS permissions and quotas

Happy data engineering! 🚀