# 📁 Project Structure & Branch Guide

## 🌳 Branch Structure

### `main` Branch
- **Purpose**: Master branch with version selection guide
- **Content**: Overview README explaining both versions
- **Use**: Starting point to choose which version to use

### `basic-version` Branch  
- **Purpose**: Simplified e-commerce data platform
- **Features**: Essential data processing, basic analytics
- **Target**: Beginners, learning, proof of concepts
- **Setup**: `./scripts/setup_project.sh`
- **Time**: 5 minutes
- **Cost**: ~$10-20/month

### `advanced-version` Branch
- **Purpose**: Enterprise-grade platform with ML and real-time features
- **Features**: Real-time analytics, ML, advanced monitoring
- **Target**: Production use, advanced users
- **Setup**: `./scripts/setup_advanced_features.sh`  
- **Time**: 10 minutes
- **Cost**: ~$50-100/month

## 📂 File Structure by Version

### Basic Version Files
```
├── README.md                          # Comprehensive basic guide
├── dags/
│   └── ecommerce_batch_pipeline.py    # Main data pipeline
├── terraform/
│   └── main.tf                        # Basic AWS infrastructure
├── scripts/
│   ├── setup_project.sh               # One-command setup
│   └── generate_sample_data.py        # Data generation
├── docker-compose.yml                 # Airflow services
└── requirements.txt                   # Python dependencies
```

### Advanced Version Files
```
├── README.md                          # Comprehensive advanced guide
├── VERSION_COMPARISON.md              # Feature comparison
├── ADVANCED_FEATURES.md               # Detailed feature docs
├── dags/
│   ├── advanced_ecommerce_pipeline.py # ML analytics pipeline
│   ├── data_quality_pipeline.py       # Quality monitoring
│   └── ecommerce_batch_pipeline.py    # Basic processing
├── lambda/
│   ├── real_time_analytics/           # Real-time processing
│   └── stream_processor/              # Event streaming
├── terraform/
│   └── main.tf                        # Full AWS infrastructure (15+ services)
├── scripts/
│   ├── setup_advanced_features.sh     # One-command advanced setup
│   ├── create_test_data.py            # Real-time test data
│   └── generate_sample_data.py        # Data generation
├── docker-compose.advanced.yml        # Advanced Airflow stack
├── dashboards/                        # Interactive dashboards
└── test_advanced_setup.py             # Comprehensive testing
```

## 🚀 How to Use

### First Time Setup
```bash
# Clone the repository
git clone <your-repo-url>
cd ecommerce-data-platform

# Choose your version
git checkout basic-version     # For learning/basics
# OR
git checkout advanced-version  # For production/advanced

# Run the setup (everything automated)
./scripts/setup_project.sh           # Basic version
# OR  
./scripts/setup_advanced_features.sh # Advanced version
```

### Switching Versions
```bash
# Switch to basic version
git checkout basic-version
./scripts/setup_project.sh

# Switch to advanced version
git checkout advanced-version  
./scripts/setup_advanced_features.sh
```

### Cleanup (Important!)
```bash
# Always cleanup to avoid AWS charges
cd terraform
terraform destroy -auto-approve
docker-compose down
```

## 📖 Documentation Quality

Each version has comprehensive documentation:

### Basic Version README
- ✅ **5-minute quick start**
- ✅ **Step-by-step manual setup**
- ✅ **Architecture overview**
- ✅ **Troubleshooting guide**
- ✅ **Customization instructions**
- ✅ **Complete cleanup guide**

### Advanced Version README  
- ✅ **10-minute quick start**
- ✅ **Enterprise architecture**
- ✅ **ML and real-time features**
- ✅ **Production deployment guide**
- ✅ **Advanced troubleshooting**
- ✅ **Scaling and optimization**
- ✅ **Security hardening**

## 🎯 Success Criteria

After following either README, you should be able to:

### Basic Version
- ✅ Deploy AWS infrastructure with Terraform
- ✅ Generate and process sample e-commerce data
- ✅ Run Airflow data pipelines
- ✅ View business reports in S3
- ✅ Understand data engineering fundamentals

### Advanced Version
- ✅ Deploy 15+ AWS services automatically
- ✅ Process real-time data streams
- ✅ Generate ML-powered customer insights
- ✅ Monitor data quality in real-time
- ✅ Set up production-ready monitoring
- ✅ Understand enterprise data architecture

## 🔄 Version Independence

- **Completely Separate**: Each version is fully independent
- **No Conflicts**: Can switch between versions safely
- **Clean Separation**: No shared state or dependencies
- **Easy Cleanup**: Each version has its own cleanup process

## 🎉 Ready to Use

Both versions are production-ready with:
- ✅ **One-command setup**
- ✅ **Comprehensive documentation**
- ✅ **Automated testing**
- ✅ **Complete cleanup**
- ✅ **Troubleshooting guides**
- ✅ **Customization examples**

**Tomorrow, you can run either version just by reading the README!** 🚀