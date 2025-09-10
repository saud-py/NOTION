# 🛒 E-commerce Data Platform

A complete, production-ready e-commerce data platform with two versions to suit different needs and skill levels.

## 🎯 Choose Your Version

### 👶 **Basic Version** - Perfect for Learning
```bash
git checkout basic-version
./scripts/setup_project.sh
```
**Features:**
- ✅ Essential data processing pipeline
- ✅ AWS S3 + Airflow integration
- ✅ Sample data generation
- ✅ Basic business reports
- ✅ 5-minute setup
- ✅ ~$10-20/month AWS costs

**Perfect for:** Beginners, learning data engineering, proof of concepts

### 🚀 **Advanced Version** - Enterprise Ready
```bash
git checkout advanced-version
./scripts/setup_advanced_features.sh
```
**Features:**
- ✅ Real-time analytics with Lambda + Kinesis
- ✅ Machine Learning customer segmentation
- ✅ Advanced data quality monitoring
- ✅ Fraud detection and alerting
- ✅ Interactive dashboards
- ✅ 15+ AWS services
- ✅ Production-ready architecture

**Perfect for:** Production use, advanced analytics, enterprise features

## 📊 Quick Comparison

| Feature | Basic | Advanced |
|---------|-------|----------|
| Setup Time | 5 min | 10 min |
| AWS Services | 6 | 15+ |
| Analytics | Reports | ML + Real-time |
| Cost/Month | $10-20 | $50-100 |
| Skill Level | Beginner | Intermediate+ |

## 🚀 Quick Start

1. **Choose your version** (see above)
2. **Run the setup script** - everything is automated
3. **Access Airflow UI** at http://localhost:8080 (admin/admin)
4. **View your results** in AWS S3 and generated reports

## 📚 What You'll Learn

### Basic Version
- Data pipeline fundamentals
- Apache Airflow basics
- AWS S3 integration
- Docker containerization
- Infrastructure as Code with Terraform

### Advanced Version
- Real-time data processing
- Machine learning in production
- Advanced monitoring and alerting
- Scalable cloud architecture
- Enterprise data engineering patterns

## 🛠️ Prerequisites

- **macOS** (optimized for Mac)
- **Docker Desktop** installed
- **AWS CLI** configured
- **Python 3.9+**
- **Terraform** (for infrastructure)

## 📖 Documentation

Each version has comprehensive documentation:
- **Basic Version**: Complete beginner-friendly guide
- **Advanced Version**: Enterprise-level documentation
- **Troubleshooting**: Common issues and solutions
- **Customization**: How to adapt for your needs

## 🎉 What You Get

### Sample Data Generated
- **1,000 Customers** with realistic profiles
- **500 Products** with categories and pricing
- **2,000 Orders** with customer relationships
- **5,000 Events** for user behavior analysis

### Business Insights (Advanced)
- **Customer Segmentation**: Champions, Loyal, At Risk customers
- **Product Performance**: Top performers and underperformers
- **Sales Forecasting**: Predictive analytics
- **Real-time Monitoring**: Live business metrics

## 🧹 Cleanup

Both versions include complete cleanup scripts to avoid AWS charges:

```bash
# Stop services and destroy AWS resources
cd terraform
terraform destroy -auto-approve
docker-compose down
```

## 🤝 Contributing

This project is designed for learning and production use. Contributions welcome!

1. Fork the repository
2. Choose your target version branch
3. Make your improvements
4. Submit a pull request

## 📄 License

MIT License - feel free to use for learning and commercial projects.

---

## 🎯 Ready to Start?

**For Learning & Basics:**
```bash
git checkout basic-version
cat README.md  # Read the basic version guide
```

**For Production & Advanced Features:**
```bash
git checkout advanced-version  
cat README.md  # Read the advanced version guide
```

**Both versions are completely independent and can be run separately!**

---

*Choose your path and start building amazing e-commerce data insights today!* 🚀