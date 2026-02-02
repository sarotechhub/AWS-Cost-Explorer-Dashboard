#!/bin/bash
# Setup script for AWS Cost Explorer Dashboard

echo "🚀 AWS Cost Explorer Dashboard Setup"
echo "===================================="
echo ""

# Check Python version
echo "Checking Python version..."
python --version

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Configure AWS credentials: aws configure"
echo "2. Copy .env.example to .env and update budget settings"
echo "3. Run: streamlit run app.py"
echo ""
