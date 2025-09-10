# 🛒 E-commerce Data Platform - Basic Version

A complete, production-ready e-commerce data platform built with Apache Airflow, AWS services, and Docker. This basic version provides essential data processing capabilities for e-commerce analytics.

## 🎯 What This Platform Does

Transform your e-commerce data into actionable insights with automated data pipelines that:
- **Extract** data from multiple sources (CSV files, APIs, databases)
- **Transform** raw data into clean, structured formats
- **Load** processed data into analytics-ready storage
- **Monitor** data quality and pipeline health
- **Generate** business reports and summaries

## 🏗️ Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Raw Data      │    │   Apache         │    │   Processed     │
│   Sources       │───▶│   Airflow        │───▶│   Data          │
│   (S3)          │    │   (Docker)       │    │   (S3)          │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Sample Data   │    │   Data Pipeline  │    │   Business      │
│   Generator     │    │   Orchestration  │    │   Reports       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🚀 Quick Start (5 Minutes)

### Prerequisites
- **macOS** (this setup is optimized for Mac)
- **Docker Desktop** installed and running
- **AWS CLI** configured with your credentials
- **Python 3.9+** installed
- **Terraform** installed

### One-Command Setup
```bash
# Clone and setup everything
git clone <your-repo-url>
cd ecommerce-data-platform
git checkout basic-version
./scripts/setup_project.sh
```

That's it! The script will:
1. ✅ Check all prerequisites
2. ✅ Create AWS infrastructure
3. ✅ Generate sample data
4. ✅ Start Airflow with Docker
5. ✅ Run your first pipeline

## � Manu al Setup (Step by Step)

If you prefer to understand each step:

### 1. Environment Setup
```bash
# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. AWS Infrastructure
```bash
# Deploy AWS resources
cd terraform
terraform init
terraform plan
terraform apply

# Note the output values (S3 bucket names, etc.)
cd ..
```

### 3. Sample Data Generation
```bash
# Generate realistic e-commerce data
python scripts/generate_sample_data.py

# Upload to S3 (bucket name from terraform output)
aws s3 cp data/ s3://your-bucket-name/raw/ --recursive
```

### 4. Start Airflow
```bash
# Start all services
export AIRFLOW_UID=$(id -u)
docker-compose up -d

# Wait for services to be ready (2-3 minutes)
# Access Airflow UI: http://localhost:8080
# Login: admin / admin
```

### 5. Run Your First Pipeline
1. Go to http://localhost:8080
2. Enable the `ecommerce_batch_pipeline` DAG
3. Click "Trigger DAG"
4. Watch your data pipeline run!

## 📊 What You Get

### Sample Data Generated
- **1,000 Customers**: Realistic customer profiles with demographics
- **500 Products**: Product catalog with categories and pricing
- **2,000 Orders**: Order history with customer relationships
- **5,000 Events**: User activity and behavior data

### Data Pipeline Features
- **Automated Processing**: Daily batch processing of e-commerce data
- **Data Validation**: Quality checks and error handling
- **Incremental Loading**: Efficient processing of new data
- **Monitoring**: Pipeline health and performance tracking
- **Scalable Architecture**: Ready for production workloads

### Business Reports
After running the pipeline, you'll find in S3:
- **Order Summaries**: Daily/weekly/monthly aggregations
- **Customer Analytics**: Purchase patterns and behavior
- **Product Performance**: Sales metrics and trends
- **Data Quality Reports**: Pipeline health and data integrity

## 🔧 Configuration

### Key Files
- `dags/ecommerce_batch_pipeline.py`: Main data pipeline
- `terraform/main.tf`: AWS infrastructure definition
- `docker-compose.yml`: Airflow services configuration
- `scripts/generate_sample_data.py`: Sample data generator

### Environment Variables
```bash
# AWS Configuration
export AWS_DEFAULT_REGION=eu-north-1
export AWS_PROFILE=default

# Airflow Configuration
export AIRFLOW_UID=$(id -u)
export AIRFLOW__CORE__LOAD_EXAMPLES=False
```

### Customization
1. **Data Sources**: Modify `scripts/generate_sample_data.py` for your data schema
2. **Pipeline Logic**: Edit `dags/ecommerce_batch_pipeline.py` for your business rules
3. **Infrastructure**: Update `terraform/main.tf` for your AWS requirements
4. **Scheduling**: Change DAG schedule in the pipeline file

## 📈 Monitoring & Operations

### Airflow Web UI
- **URL**: http://localhost:8080
- **Username**: admin
- **Password**: admin

### Key Monitoring Points
- **DAG Success Rate**: Pipeline execution success
- **Task Duration**: Processing time trends
- **Data Volume**: Records processed per run
- **Error Logs**: Failure analysis and debugging

### Common Operations
```bash
# View logs
docker-compose logs -f airflow-scheduler

# Restart services
docker-compose restart

# Stop everything
docker-compose down

# Check AWS resources
terraform -chdir=terraform show
```

## 🛠️ Troubleshooting

### Common Issues

**1. Docker Services Won't Start**
```bash
# Check Docker is running
docker info

# Reset everything
docker-compose down
docker system prune -f
docker-compose up -d
```

**2. AWS Access Issues**
```bash
# Verify credentials
aws sts get-caller-identity

# Check region
aws configure get region
```

**3. Pipeline Failures**
```bash
# Check Airflow logs
docker-compose logs airflow-scheduler

# Test individual tasks
docker exec -it airflow-scheduler airflow tasks test ecommerce_batch_pipeline extract_data 2024-01-01
```

**4. S3 Access Denied**
```bash
# Verify bucket permissions
aws s3 ls s3://your-bucket-name/

# Check IAM policies in terraform/main.tf
```

### Getting Help
1. Check the logs: `docker-compose logs -f`
2. Verify AWS resources: `terraform -chdir=terraform show`
3. Test connectivity: `aws s3 ls`
4. Review pipeline code: `dags/ecommerce_batch_pipeline.py`

## 🧹 Cleanup

When you're done experimenting:

```bash
# Stop Docker services
docker-compose down

# Destroy AWS resources (to avoid charges)
cd terraform
terraform destroy -auto-approve
cd ..

# Clean up local files
docker system prune -f
```

## 📚 Next Steps

### Scaling Up
1. **Add More Data Sources**: Connect to databases, APIs, or streaming data
2. **Advanced Analytics**: Implement customer segmentation, forecasting
3. **Real-time Processing**: Add streaming data pipelines
4. **Data Quality**: Implement comprehensive validation rules
5. **Visualization**: Connect to BI tools like Tableau or PowerBI

### Production Readiness
1. **Security**: Implement proper IAM roles and encryption
2. **Monitoring**: Add CloudWatch alerts and notifications
3. **Backup**: Implement data backup and recovery procedures
4. **CI/CD**: Automate deployments with GitHub Actions
5. **Multi-Environment**: Set up dev/staging/production environments

### Advanced Features
Want more advanced capabilities? Check out the `advanced-version` branch which includes:
- Real-time analytics with Lambda and Kinesis
- Machine learning-powered customer segmentation
- Advanced data quality monitoring
- Interactive dashboards
- Fraud detection and alerting

```bash
git checkout advanced-version
```

## 🤝 Contributing

This is a learning project, but contributions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

---

## 🎉 Success Checklist

After setup, you should have:
- ✅ Airflow UI accessible at http://localhost:8080
- ✅ AWS S3 buckets with sample data
- ✅ Running data pipeline processing e-commerce data
- ✅ Generated business reports in S3
- ✅ Monitoring and logging capabilities

**Ready to build amazing data-driven e-commerce insights!** 🚀

---

*Last updated: $(date)*
*Version: Basic E-commerce Data Platform v1.0*