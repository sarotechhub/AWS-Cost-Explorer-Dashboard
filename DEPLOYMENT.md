# Deployment Guide - AWS Cost Explorer Dashboard

## Table of Contents
1. [Local Development](#local-development)
2. [Streamlit Cloud Deployment](#streamlit-cloud-deployment)
3. [AWS Deployment Options](#aws-deployment-options)
4. [Docker Deployment](#docker-deployment)
5. [Troubleshooting](#troubleshooting)

---

## Local Development

### Prerequisites
- Python 3.8+
- AWS Account with billing access
- Git

### Step-by-Step Setup

#### Windows
```bash
# 1. Navigate to project directory
cd "c:\SARAVANA\PYTHON\STREAMLIT\AWS Cost Explorer Dashboard"

# 2. Run setup script
setup.bat

# 3. Configure AWS credentials
aws configure

# 4. Create .env file
copy .env.example .env

# 5. Edit .env with your settings (optional)
# Set MONTHLY_BUDGET, ALERT_THRESHOLD, etc.

# 6. Run the app
streamlit run app.py
```

#### macOS/Linux
```bash
# 1. Navigate to project directory
cd ~/path/to/AWS\ Cost\ Explorer\ Dashboard

# 2. Run setup script
bash setup.sh

# 3. Configure AWS credentials
aws configure

# 4. Create .env file
cp .env.example .env

# 5. Edit .env with your settings (optional)
nano .env

# 6. Run the app
streamlit run app.py
```

### Development Tips
- Use `streamlit run app.py --logger.level=debug` for debugging
- Cache results are stored in `.streamlit/cache/`
- Modify `config.py` for custom settings
- Check `.streamlit/config.toml` for Streamlit configuration

---

## Streamlit Cloud Deployment

### Prerequisites
- GitHub account
- Streamlit Cloud account (free at https://streamlit.io/cloud)
- Your project pushed to GitHub
- AWS Access Key ID and Secret Access Key

### Steps

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Initial commit: AWS Cost Explorer Dashboard"
   git push origin main
   ```

2. **Create Streamlit Cloud Account**
   - Go to https://share.streamlit.io
   - Sign up with GitHub

3. **Deploy the App**
   - Click "New app"
   - Select your repository
   - Select branch (usually `main`)
   - Set Main file path: `app.py`

4. **App Ready!**
   ✨ **NEW:** The app now accepts AWS credentials directly through the UI!
   - No need to configure secrets in Streamlit Cloud
   - Simply enter your AWS credentials when prompted
   - Click "Validate & Connect"
   - Your credentials are securely transmitted and NOT stored

### Optional: Use Streamlit Cloud Secrets (For Automation)
If you want to pre-fill credentials via environment variables:
   - Go to App settings
   - Click "Secrets"
   - Add your AWS credentials:
     ```
     AWS_ACCESS_KEY_ID = "your_key"
     AWS_SECRET_ACCESS_KEY = "your_secret"
     AWS_REGION = "us-east-1"
     MONTHLY_BUDGET = "1000"
     DAILY_BUDGET = "35"
     ALERT_THRESHOLD = "80"
     WARNING_THRESHOLD = "60"
     ```
   - The app will use these if provided, otherwise users enter them in the UI

5. **Share Your App**
   - Streamlit Cloud generates a URL
   - Share it with your team

### Benefits of Streamlit Cloud
- Free hosting for public apps
- Automatic updates from GitHub
- Easy secret management
- Built-in analytics

---

## AWS Deployment Options

### Option 1: AWS App Runner (Recommended)

#### Prerequisites
- AWS Account
- Docker image in ECR
- IAM role with necessary permissions

#### Steps

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.9-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   EXPOSE 8501

   CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
   ```

2. **Build and Push Image**
   ```bash
   docker build -t aws-cost-dashboard .
   docker tag aws-cost-dashboard:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/aws-cost-dashboard:latest
   docker push <account-id>.dkr.ecx.us-east-1.amazonaws.com/aws-cost-dashboard:latest
   ```

3. **Deploy to App Runner**
   - Go to AWS App Runner console
   - Create new service
   - Select image from ECR
   - Configure environment variables
   - Deploy

### Option 2: AWS EC2

#### Prerequisites
- EC2 instance (t3.small or larger)
- Security group with port 8501 open
- Ubuntu/Amazon Linux OS

#### Steps

1. **SSH into Instance**
   ```bash
   ssh -i your-key.pem ec2-user@your-instance.compute-1.amazonaws.com
   ```

2. **Install Dependencies**
   ```bash
   sudo yum update -y
   sudo yum install python3 python3-pip git -y
   ```

3. **Clone Repository**
   ```bash
   git clone your-repo-url
   cd AWS\ Cost\ Explorer\ Dashboard
   ```

4. **Setup Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Configure AWS Credentials**
   ```bash
   aws configure
   # Or set environment variables
   export AWS_ACCESS_KEY_ID="your_key"
   export AWS_SECRET_ACCESS_KEY="your_secret"
   ```

6. **Create Systemd Service**
   ```bash
   sudo nano /etc/systemd/system/streamlit.service
   ```

   ```ini
   [Unit]
   Description=Streamlit AWS Cost Dashboard
   After=network.target

   [Service]
   Type=simple
   User=ec2-user
   WorkingDirectory=/home/ec2-user/AWS\ Cost\ Explorer\ Dashboard
   Environment="PATH=/home/ec2-user/AWS\ Cost\ Explorer\ Dashboard/venv/bin"
   ExecStart=/home/ec2-user/AWS\ Cost\ Explorer\ Dashboard/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

7. **Start Service**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable streamlit
   sudo systemctl start streamlit
   ```

8. **Access Application**
   - Go to `http://your-instance-ip:8501`

### Option 3: AWS Lambda + API Gateway (Advanced)

This approach requires serverless framework and is more complex. Consider Zappa for easier deployment.

---

## Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create .streamlit directory if not exists
RUN mkdir -p .streamlit

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
```

### Build and Run

```bash
# Build image
docker build -t aws-cost-dashboard .

# Run locally
docker run -p 8501:8501 \
  -e AWS_ACCESS_KEY_ID="your_key" \
  -e AWS_SECRET_ACCESS_KEY="your_secret" \
  -e AWS_REGION="us-east-1" \
  aws-cost-dashboard

# Run with environment file
docker run -p 8501:8501 --env-file .env aws-cost-dashboard
```

### Docker Compose

```yaml
version: '3.8'

services:
  streamlit:
    build: .
    ports:
      - "8501:8501"
    environment:
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - AWS_REGION=${AWS_REGION}
      - MONTHLY_BUDGET=${MONTHLY_BUDGET}
      - ALERT_THRESHOLD=${ALERT_THRESHOLD}
    volumes:
      - ./.streamlit:/app/.streamlit
    restart: unless-stopped
```

Run with: `docker-compose up`

---

## Performance Optimization

### For Production

1. **Enable Caching**
   - Streamlit caches by default
   - Use `@st.cache_resource` for expensive operations

2. **Optimize Data Queries**
   - Limit date ranges
   - Pre-aggregate data when possible

3. **Use CDN**
   - For static assets
   - CloudFront with S3

4. **Monitor Performance**
   - Use CloudWatch for monitoring
   - Set up alarms for high costs

---

## Monitoring and Logging

### CloudWatch Logs
```bash
# View logs
aws logs tail /aws/ec2/streamlit --follow

# Create log group
aws logs create-log-group --log-group-name /streamlit/app
```

### Health Checks
- Streamlit provides built-in health endpoint at `/_stcore/health`
- Use with ELB for automatic instance recovery

---

## Security Considerations

1. **Credentials Management**
   - Never hardcode credentials
   - Use IAM roles for EC2/ECS
   - Use Streamlit secrets for Cloud deployment
   - Rotate access keys regularly

2. **Network Security**
   - Use VPC for EC2 instances
   - Restrict security group ingress
   - Use HTTPS/TLS in production
   - Place behind Application Load Balancer

3. **API Limits**
   - Implement rate limiting
   - Monitor API usage
   - Cache results aggressively

4. **Access Control**
   - Use authentication with Streamlit Cloud
   - Implement OAuth for enterprise
   - Audit access logs

---

## Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# macOS/Linux
lsof -i :8501
kill -9 <PID>

# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F
```

**AWS Credentials Error**
```bash
# Check credentials
aws sts get-caller-identity

# Refresh credentials
aws configure
```

**Module Import Errors**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check Python version
python --version
```

**Out of Memory**
- Increase instance size
- Reduce cache size
- Optimize data queries

### Getting Help

1. Check logs: `streamlit logs`
2. Enable debug mode: `--logger.level=debug`
3. Review AWS documentation
4. Check Streamlit community forums

---

## Maintenance

### Regular Tasks
1. Update dependencies: `pip install --upgrade -r requirements.txt`
2. Review billing data for anomalies
3. Rotate AWS credentials
4. Monitor application performance
5. Back up configuration files

### Backup Strategy
- Store configuration in version control
- Backup .env files securely
- Use AWS Backup for EC2 snapshots

---

## Cost Optimization for Deployment

### Streamlit Cloud
- Free tier: Perfect for personal use
- No infrastructure costs

### AWS EC2
- Use t3.small ($0.0208/hour)
- Stop during non-business hours
- Use Reserved Instances for long-term

### App Runner
- ~$1/month for minimal usage
- Auto-scales with traffic

---

For more information, refer to:
- [Streamlit Documentation](https://docs.streamlit.io/library/get-started/deployment)
- [AWS App Runner](https://docs.aws.amazon.com/apprunner/latest/userguide/)
- [Docker Documentation](https://docs.docker.com/)
