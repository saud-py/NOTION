#!/bin/bash

# E-commerce Data Platform Setup Script
# This script sets up the complete project environment

set -e  # Exit on any error

echo "🚀 Setting up E-commerce Data Platform..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if AWS CLI is installed
    if ! command -v aws &> /dev/null; then
        print_error "AWS CLI is not installed. Please install it first."
        echo "Run: brew install awscli"
        exit 1
    fi
    
    # Check if Python 3.9+ is installed
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install it first."
        echo "Run: brew install python@3.11"
        exit 1
    fi
    
    # Check if Terraform is installed
    if ! command -v terraform &> /dev/null; then
        print_error "Terraform is not installed. Please install it first."
        echo "Run: brew install terraform"
        exit 1
    fi
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install it first."
        echo "Run: brew install --cask docker"
        exit 1
    fi
    
    print_status "All prerequisites are installed ✅"
}

# Setup Python environment
setup_python_env() {
    print_status "Setting up Python virtual environment..."
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_status "Virtual environment created"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install requirements
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
        print_status "Python dependencies installed ✅"
    else
        print_warning "requirements.txt not found"
    fi
}

# Check AWS configuration
check_aws_config() {
    print_status "Checking AWS configuration..."
    
    # Check if AWS is configured
    if ! aws sts get-caller-identity &> /dev/null; then
        print_error "AWS CLI is not configured. Please run 'aws configure' first."
        exit 1
    fi
    
    # Get AWS account info
    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    REGION=$(aws configure get region)
    
    print_status "AWS Account ID: $ACCOUNT_ID"
    print_status "AWS Region: $REGION"
    
    # Verify region is eu-north-1
    if [ "$REGION" != "eu-north-1" ]; then
        print_warning "AWS region is set to $REGION, but project is configured for eu-north-1"
        print_warning "Consider running: aws configure set region eu-north-1"
    fi
    print_status "AWS configuration verified ✅"
}

# Generate sample data
generate_sample_data() {
    print_status "Generating sample data..."
    
    if [ -f "scripts/generate_sample_data.py" ]; then
        python scripts/generate_sample_data.py
        print_status "Sample data generated ✅"
    else
        print_warning "Sample data generation script not found"
    fi
}

# Setup infrastructure with Terraform
setup_infrastructure() {
    print_status "Setting up AWS infrastructure with Terraform..."
    
    cd terraform
    
    # Initialize Terraform
    terraform init
    
    # Plan infrastructure
    print_status "Planning infrastructure changes..."
    terraform plan -out=tfplan
    
    # Ask for confirmation
    echo ""
    read -p "Do you want to apply these infrastructure changes? (y/N): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Apply infrastructure
        terraform apply tfplan
        
        # Get outputs
        DATA_LAKE_BUCKET=$(terraform output -raw data_lake_bucket)
        GLUE_SCRIPTS_BUCKET=$(terraform output -raw glue_scripts_bucket)
        
        print_status "Infrastructure created successfully ✅"
        print_status "Data Lake Bucket: $DATA_LAKE_BUCKET"
        print_status "Glue Scripts Bucket: $GLUE_SCRIPTS_BUCKET"
        
        # Save outputs to file
        cat > ../terraform_outputs.env << EOF
DATA_LAKE_BUCKET=$DATA_LAKE_BUCKET
GLUE_SCRIPTS_BUCKET=$GLUE_SCRIPTS_BUCKET
EOF
        
    else
        print_warning "Infrastructure setup skipped"
    fi
    
    cd ..
}

# Upload sample data to S3
upload_sample_data() {
    if [ -f "terraform_outputs.env" ]; then
        source terraform_outputs.env
        
        print_status "Uploading sample data to S3..."
        
        # Upload data files
        if [ -d "data" ]; then
            aws s3 sync data/ s3://$DATA_LAKE_BUCKET/raw/ --exclude "README.md"
            print_status "Sample data uploaded to S3 ✅"
        else
            print_warning "Data directory not found"
        fi
    else
        print_warning "Terraform outputs not found. Skipping data upload."
    fi
}

# Setup Airflow
setup_airflow() {
    print_status "Setting up Airflow..."
    
    # Create necessary directories
    mkdir -p logs plugins
    
    # Set Airflow UID
    export AIRFLOW_UID=50000
    
    # Build and start Airflow
    print_status "Building Airflow Docker image..."
    docker-compose build
    
    print_status "Starting Airflow services..."
    docker-compose up -d
    
    # Wait for Airflow to be ready
    print_status "Waiting for Airflow to be ready..."
    sleep 30
    
    # Set Airflow variables
    if [ -f "terraform_outputs.env" ]; then
        source terraform_outputs.env
        
        docker-compose exec -T airflow-webserver airflow variables set DATA_LAKE_BUCKET $DATA_LAKE_BUCKET
        docker-compose exec -T airflow-webserver airflow variables set GLUE_SCRIPTS_BUCKET $GLUE_SCRIPTS_BUCKET
        
        print_status "Airflow variables configured ✅"
    fi
    
    print_status "Airflow is running at http://localhost:8080"
    print_status "Username: admin, Password: admin"
}

# Main setup function
main() {
    echo "🎯 E-commerce Data Platform Setup"
    echo "=================================="
    echo ""
    
    check_prerequisites
    setup_python_env
    check_aws_config
    generate_sample_data
    setup_infrastructure
    upload_sample_data
    setup_airflow
    
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Access Airflow UI at http://localhost:8080 (admin/admin)"
    echo "2. Review the DAGs and trigger the ecommerce_batch_pipeline"
    echo "3. Monitor the pipeline execution"
    echo "4. Explore the processed data in S3"
    echo ""
    echo "To stop Airflow: docker-compose down"
    echo "To restart Airflow: docker-compose up -d"
}

# Run main function
main