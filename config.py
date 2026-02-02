"""Configuration module for AWS Cost Explorer Dashboard"""

import os
from datetime import datetime, timedelta

# AWS Configuration
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')

# Budget Configuration (in USD)
MONTHLY_BUDGET = float(os.getenv('MONTHLY_BUDGET', 1000.0))
DAILY_BUDGET = float(os.getenv('DAILY_BUDGET', 35.0))

# Alert thresholds (percentage of budget)
ALERT_THRESHOLD = float(os.getenv('ALERT_THRESHOLD', 80))  # 80% of budget
WARNING_THRESHOLD = float(os.getenv('WARNING_THRESHOLD', 60))  # 60% of budget

# Top services to display
TOP_SERVICES_COUNT = 10

# Date ranges
def get_last_30_days():
    """Get date range for last 30 days"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    return start_date, end_date

def get_current_month():
    """Get date range for current month"""
    today = datetime.now()
    start_date = datetime(today.year, today.month, 1)
    end_date = today
    return start_date, end_date

def get_last_month():
    """Get date range for last month"""
    today = datetime.now()
    first_day_this_month = datetime(today.year, today.month, 1)
    last_day_last_month = first_day_this_month - timedelta(days=1)
    first_day_last_month = datetime(last_day_last_month.year, last_day_last_month.month, 1)
    return first_day_last_month, last_day_last_month

# Streamlit configuration
STREAMLIT_CONFIG = {
    'page_title': 'AWS Cost Explorer Dashboard',
    'page_icon': '💰',
    'layout': 'wide',
    'initial_sidebar_state': 'expanded'
}

# Color scheme
COLORS = {
    'primary': '#FF9900',  # AWS Orange
    'secondary': '#232F3E',  # AWS Dark Blue
    'success': '#27AE60',
    'warning': '#F39C12',
    'danger': '#E74C3C',
    'info': '#3498DB'
}
