# 🎉 AWS Cost Explorer Dashboard

A **production-ready** Streamlit-based dashboard for real-time AWS billing analysis with budget alerts, cost breakdowns, and interactive visualizations.

## ✨ Key Features

✅ **Real-time Cost Tracking** - Fetch AWS billing data via Cost Explorer API
✅ **Service-wise Breakdown** - Visualize costs across AWS services (top 10)
✅ **Daily/Monthly Charts** - Track cost trends with interactive line charts
✅ **Budget Alerts** - Get warnings when approaching budget limits
✅ **Regional Analysis** - Break down costs by AWS region
✅ **Cost Projections** - Forecast monthly costs based on current spending
✅ **Interactive Dashboards** - Beautiful Plotly charts with hover/zoom
✅ **Professional UI** - AWS-themed design with responsive layout

## � Quick Start (5 Minutes)

### Step 1: Install Dependencies
**Windows:**
```bash
cd "c:\SARAVANA\PYTHON\STREAMLIT\AWS Cost Explorer Dashboard"
setup.bat
```

**macOS/Linux:**
```bash
cd ~/path/to/AWS\ Cost\ Explorer\ Dashboard
bash setup.sh
```

**Manual:**
```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Run the App
```bash
streamlit run app.py
```
🌐 Open: **http://localhost:8501**

### Step 3: Enter AWS Credentials
The app will prompt you to enter:
- AWS Access Key ID
- AWS Secret Access Key
- AWS Region

Click **Validate & Connect** to authenticate

---

## 📋 Prerequisites

- Python 3.8+
- AWS Account with Cost Explorer API access
- AWS Access Key ID and Secret Access Key

## � Configuration

### Budget Settings (Optional)
Edit `.env` file to customize:
```
AWS_REGION=us-east-1
MONTHLY_BUDGET=1000.0        # Monthly spending limit
DAILY_BUDGET=35.0             # Daily spending limit
ALERT_THRESHOLD=80            # Alert at 80% of budget
WARNING_THRESHOLD=60          # Warning at 60% of budget
```

Or adjust in the app sidebar in real-time!

### AWS Credentials
**New Feature:** Credentials can now be entered directly in the app UI!

The app accepts credentials via:

**Method 1: UI Input (Recommended for Streamlit Cloud)** ✨
- Enter your credentials in the app sidebar
- Click "Validate & Connect"
- Credentials are NOT stored locally
- Perfect for shared deployments

**Method 2: Environment Variables (Local Development)**
```bash
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_DEFAULT_REGION="us-east-1"
```

**Method 3: AWS CLI (Local Development)**
```bash
aws configure
# Enter your AWS Access Key ID, Secret Access Key, and region
```

---

## 📊 Dashboard Components

### 1. **Budget Alerts**
- Real-time budget percentage
- Projected monthly costs
- Visual warnings (yellow/red)

### 2. **Key Metrics**
- Total cost
- Average daily cost
- Max/Min daily costs

### 3. **Services Tab**
- Top 10 services by cost (bar chart)
- Service distribution (pie chart)
- Complete cost table

### 4. **Daily Trends Tab**
- Daily cost line chart
- Cost pattern analysis
- Anomaly detection

### 5. **Regions Tab**
- Regional cost breakdown
- Region comparison charts

### 6. **Budget Analysis Tab**
- Monthly/daily budget gauges
- Cost projections
- Budget variance

---

## 🔐 AWS IAM Permissions

Required minimum permissions:
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ce:GetCostAndUsage",
                "sts:GetCallerIdentity"
            ],
            "Resource": "*"
        }
    ]
}
```

Or simply attach the AWS managed policy: **`AWSBillingReadOnlyAccess`**

---

## 📁 Project Structure

```
AWS Cost Explorer Dashboard/
├── app.py                    # Main Streamlit app
├── aws_utils.py             # AWS integration
├── config.py                # Configuration
├── requirements.txt         # Dependencies
├── .env.example            # Environment template
├── .gitignore              # Git exclusions
├── .streamlit/config.toml  # Streamlit config
├── Dockerfile              # Docker image
├── docker-compose.yml      # Docker compose
├── setup.bat               # Windows setup
├── setup.sh                # Unix setup
├── README.md               # This file
└── DEPLOYMENT.md           # Deployment guide
```

---

## 📦 Tech Stack

| Component | Version |
|-----------|---------|
| Streamlit | 1.28.1 |
| Boto3 (AWS SDK) | 1.26.137 |
| Pandas | 2.0.3 |
| Plotly | 5.15.0 |
| Python | 3.8+ |

---

## 🚢 Deployment Options

### Local Development
```bash
streamlit run app.py
```

### Docker
```bash
docker-compose up
# Access at http://localhost:8501
```

### Streamlit Cloud (Free)
1. Push to GitHub
2. Go to https://share.streamlit.io
3. Connect your repo
4. Deploy!

### AWS (App Runner / EC2)
See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed guides

---

## 🛠️ Troubleshooting

### AWS Credentials Error
```bash
# Verify credentials
aws sts get-caller-identity

# Reconfigure if needed
aws configure
```

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8501
kill -9 <PID>
```

### No Data Displayed
- Verify AWS account has billing data
- Try selecting a longer date range
- Check IAM permissions (needs Cost Explorer access)

### Module Import Errors
```bash
pip install --upgrade -r requirements.txt
```

---

## ⚠️ How to Stop the App

Press **Ctrl+C** in the terminal where Streamlit is running:
```bash
^C
```

Or kill the process:
```bash
# Windows
taskkill /PID <PID> /F

# macOS/Linux  
kill -9 <PID>
```

---

## 💡 Cost Optimization Tips

1. **Identify Unused Services** - Use service breakdown
2. **Regional Analysis** - Move workloads to cheaper regions
3. **Reserved Instances** - Use for predictable workloads
4. **Spot Instances** - Use for non-critical tasks
5. **Right-sizing** - Downsize over-provisioned instances

---

## 📞 Support & Resources

- [Streamlit Docs](https://docs.streamlit.io/)
- [AWS Cost Explorer API](https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/)
- [AWS Billing Documentation](https://docs.aws.amazon.com/billing/)

---

## 📄 License

Open source - Free to use and modify

---

## 📝 Version

**Version:** 1.0.0  
**Created:** February 2, 2026  
**Status:** Production Ready ✅
- Cost analysis by AWS region
- Regional distribution visualization
- Region cost comparison

### Budget Analysis
- Monthly budget gauge
- Daily budget gauge
- Cost projections for the current month
- Budget variance analysis

## ⚙️ Configuration

### Budget Settings

Modify the budget thresholds in `.env` or via the sidebar:

```python
MONTHLY_BUDGET = 1000.0      # Monthly budget in USD
DAILY_BUDGET = 35.0           # Daily budget in USD
ALERT_THRESHOLD = 80          # Alert when 80% of budget is used
WARNING_THRESHOLD = 60        # Warning when 60% of budget is used
```

### Date Ranges

The dashboard supports multiple date range options:
- **Last 30 Days**: Past 30 days from today
- **Current Month**: From first day of current month to today
- **Last Month**: Full previous month
- **Custom**: User-defined date range

## 🔐 Required IAM Permissions

Create an IAM policy with the following permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "AWSCostExplorerAccess",
            "Effect": "Allow",
            "Action": [
                "ce:GetCostAndUsage",
                "ce:GetCostForecast",
                "ce:GetReservationCoverageDetails",
                "ce:GetReservationPurchaseRecommendation",
                "ce:GetReservationUtilization",
                "ce:GetRightsizingRecommendation"
            ],
            "Resource": "*"
        },
        {
            "Sid": "STSAccess",
            "Effect": "Allow",
            "Action": [
                "sts:GetCallerIdentity"
            ],
            "Resource": "*"
        }
    ]
}
```

## 📁 Project Structure

```
AWS Cost Explorer Dashboard/
├── app.py                      # Main Streamlit application
├── aws_utils.py               # AWS Cost Explorer utilities
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── .streamlit/
│   └── config.toml           # Streamlit configuration
└── README.md                 # This file
```

## 🐛 Troubleshooting

### AWS Credentials Not Found

**Error**: `❌ AWS Credentials Not Found`

**Solution**:
1. Verify AWS credentials are configured: `aws configure list`
2. Check environment variables are set correctly
3. Ensure IAM user has appropriate permissions

### Access Denied to Cost Explorer API

**Error**: `User is not authorized to perform: ce:GetCostAndUsage`

**Solution**:
1. Attach `AWSBillingReadOnlyAccess` policy to your IAM user
2. Ensure you're using the correct AWS account
3. Check that the IAM role/user has Cost Explorer API access

### No Data Displayed

**Possible Causes**:
1. Incorrect date range selected
2. No AWS charges in the selected period
3. AWS account is too new (Cost Explorer requires some historical data)

**Solution**:
1. Try selecting a longer date range
2. Verify AWS charges exist in AWS Console
3. Wait a few days for billing data to accumulate

### Slow Performance

**Solution**:
1. Reduce the date range
2. The first load may take longer - results are cached
3. Check your AWS API rate limits
4. Consider using shorter date ranges for daily analysis

## 📈 Performance Tips

1. **Cache Results**: The app caches data for better performance
2. **Limit Date Range**: Shorter ranges load faster
3. **Monitor API Calls**: AWS Cost Explorer has rate limits
4. **Use During Off-Peak**: Run analysis during low-traffic periods

## 🚀 Deployment

### Deploy to Streamlit Cloud

1. Push your repository to GitHub
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Click "New app"
4. Select your repository and branch
5. Set environment variables in Streamlit Cloud settings:
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `AWS_REGION`
   - `MONTHLY_BUDGET`

### Deploy to AWS

#### Option 1: AWS App Runner
1. Create a Dockerfile
2. Push to ECR
3. Deploy via App Runner

#### Option 2: EC2 Instance
1. SSH into instance
2. Clone repository
3. Install dependencies
4. Use systemd or supervisor for process management

#### Option 3: AWS Lambda + API Gateway (Advanced)
Consider using AWS Lambda for serverless deployment

## 📝 Requirements.txt

```
streamlit==1.28.1
boto3==1.26.137
botocore==1.29.137
pandas==2.0.3
plotly==5.15.0
python-dotenv==1.0.0
pytz==2023.3
```

## 🔄 Updating Dependencies

```bash
pip install --upgrade -r requirements.txt
```

## 📞 Support & Documentation

- [Streamlit Documentation](https://docs.streamlit.io/)
- [AWS Cost Explorer API](https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_GetCostAndUsage.html)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [AWS Billing Documentation](https://docs.aws.amazon.com/billing/)

## 📜 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 🎓 Learning Resources

- [AWS Cost Optimization](https://aws.amazon.com/aws-cost-management/aws-cost-optimization/)
- [Cost Explorer Documentation](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)
- [Streamlit Best Practices](https://docs.streamlit.io/library/get-started)

## 📊 Cost Optimization Tips

1. **Identify Unused Services**: Use the service breakdown to find underutilized services
2. **Reserved Instances**: Consider Reserved Instances for predictable workloads
3. **Spot Instances**: Use for non-critical, interruptible workloads
4. **Right-sizing**: Analyze instance usage and downsize if possible
5. **Regional Analysis**: Move workloads to cheaper regions if applicable

## 🔔 Next Steps

1. Configure AWS credentials
2. Adjust budget thresholds in `.env`
3. Run the application
4. Monitor your AWS costs regularly
5. Set up automated cost alerts in AWS

---

**Created with ❤️ for AWS Cost Optimization**
