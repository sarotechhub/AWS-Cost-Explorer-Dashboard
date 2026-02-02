import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

from aws_utils import AWSCostExplorer, check_aws_credentials
from config import (
    STREAMLIT_CONFIG, MONTHLY_BUDGET, DAILY_BUDGET, 
    ALERT_THRESHOLD, WARNING_THRESHOLD, TOP_SERVICES_COUNT,
    get_last_30_days, get_current_month, get_last_month, COLORS
)

# Load environment variables
load_dotenv()

# Configure Streamlit
st.set_page_config(**STREAMLIT_CONFIG)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #FF9900;
    }
    .alert-card {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #F39C12;
    }
    .danger-card {
        background-color: #f8d7da;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #E74C3C;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_ce_client(access_key, secret_key, region):
    """Get AWS Cost Explorer client with provided credentials"""
    return AWSCostExplorer(region=region, access_key=access_key, secret_key=secret_key)


def format_currency(value):
    """Format value as currency"""
    return f"${value:,.2f}"


def create_budget_gauge(current_cost, budget, title):
    """Create a budget gauge chart"""
    percentage = (current_cost / budget * 100) if budget > 0 else 0
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=percentage,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title},
        delta={'reference': 100, 'suffix': "%"},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 60], 'color': "#27AE60"},
                {'range': [60, 80], 'color': "#F39C12"},
                {'range': [80, 100], 'color': "#E74C3C"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig.update_layout(height=300, margin={'l': 20, 'r': 20, 't': 20, 'b': 20})
    return fig


def display_alerts(ce_client, current_month_start, current_month_end, today):
    """Display budget alerts"""
    st.subheader("📢 Budget Alerts")
    
    total_cost = ce_client.get_total_cost(current_month_start, current_month_end)
    budget_used_pct = (total_cost / MONTHLY_BUDGET * 100) if MONTHLY_BUDGET > 0 else 0
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            "Monthly Budget Used",
            f"{budget_used_pct:.1f}%",
            f"{format_currency(total_cost)} / {format_currency(MONTHLY_BUDGET)}"
        )
    
    with col2:
        if today.month == 12:
            remaining_days = (datetime(today.year + 1, 1, 1) - today).days
        else:
            remaining_days = (datetime(today.year, today.month + 1, 1) - today).days
        
        if remaining_days > 0:
            projected_cost = (total_cost / (today.day)) * (today.day + remaining_days)
        else:
            projected_cost = total_cost
        
        st.metric(
            "Projected Monthly Cost",
            format_currency(projected_cost),
            f"Based on {today.day} days of usage"
        )
    
    # Alert conditions
    if budget_used_pct >= ALERT_THRESHOLD:
        st.markdown("""
        <div class="danger-card">
            <strong>🚨 ALERT:</strong> You have exceeded {:.1f}% of your monthly budget!<br>
            Current: {} | Budget: {}
        </div>
        """.format(budget_used_pct, format_currency(total_cost), format_currency(MONTHLY_BUDGET)), 
        unsafe_allow_html=True)
    elif budget_used_pct >= WARNING_THRESHOLD:
        st.markdown("""
        <div class="alert-card">
            <strong>⚠️ WARNING:</strong> You are approaching your monthly budget limit ({:.1f}% used)<br>
            Current: {} | Budget: {}
        </div>
        """.format(budget_used_pct, format_currency(total_cost), format_currency(MONTHLY_BUDGET)), 
        unsafe_allow_html=True)
    else:
        st.success(f"✅ You are within budget ({budget_used_pct:.1f}% used)")


def display_service_breakdown(df_service_costs):
    """Display service-wise cost breakdown"""
    st.subheader("📊 Service-wise Cost Breakdown")
    
    if df_service_costs is not None and not df_service_costs.empty:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Bar chart for top services
            fig = px.bar(
                df_service_costs.head(TOP_SERVICES_COUNT),
                x='Service',
                y='Cost',
                title=f"Top {TOP_SERVICES_COUNT} Services by Cost",
                labels={'Cost': 'Cost ($)', 'Service': 'AWS Service'},
                color='Cost',
                color_continuous_scale='Oranges'
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Pie chart for service distribution
            fig_pie = px.pie(
                df_service_costs.head(10),
                values='Cost',
                names='Service',
                title="Service Distribution (Top 10)"
            )
            fig_pie.update_layout(height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # Display table
        st.write("**Full Service Cost Details:**")
        df_display = df_service_costs.copy()
        df_display['Cost'] = df_display['Cost'].apply(format_currency)
        st.dataframe(df_display, use_container_width=True, hide_index=True)


def display_daily_trends(df_daily):
    """Display daily cost trends"""
    st.subheader("📈 Daily Cost Trends")
    
    if df_daily is not None and not df_daily.empty:
        fig = px.line(
            df_daily,
            x='Date',
            y='Cost',
            title='Daily Costs',
            markers=True,
            labels={'Cost': 'Cost ($)', 'Date': 'Date'}
        )
        fig.update_layout(height=400, hovermode='x unified')
        fig.update_traces(line={'color': '#FF9900', 'width': 2})
        st.plotly_chart(fig, use_container_width=True)
        
        # Daily statistics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Avg Daily Cost", format_currency(df_daily['Cost'].mean()))
        with col2:
            st.metric("Max Daily Cost", format_currency(df_daily['Cost'].max()))
        with col3:
            st.metric("Min Daily Cost", format_currency(df_daily['Cost'].min()))
        with col4:
            st.metric("Total Cost", format_currency(df_daily['Cost'].sum()))


def display_region_breakdown(df_region):
    """Display region-wise cost breakdown"""
    st.subheader("🌍 Region-wise Cost Breakdown")
    
    if df_region is not None and not df_region.empty:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig = px.bar(
                df_region,
                x='Region',
                y='Cost',
                title="Costs by Region",
                labels={'Cost': 'Cost ($)', 'Region': 'AWS Region'},
                color='Cost',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig_pie = px.pie(
                df_region,
                values='Cost',
                names='Region',
                title="Region Distribution"
            )
            fig_pie.update_layout(height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # Display table
        st.write("**Region Cost Details:**")
        df_display = df_region.copy()
        df_display['Cost'] = df_display['Cost'].apply(format_currency)
        st.dataframe(df_display, use_container_width=True, hide_index=True)


def main():
    """Main application"""
    st.title("💰 AWS Cost Explorer Dashboard")
    st.markdown("Real-time AWS billing analytics and cost optimization insights")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # AWS Credentials Section
        st.subheader("🔐 AWS Credentials")
        st.info("Enter your AWS credentials below. Your credentials are secure and not stored.")
        
        # Initialize session state for credentials
        if 'aws_access_key' not in st.session_state:
            st.session_state.aws_access_key = ""
        if 'aws_secret_key' not in st.session_state:
            st.session_state.aws_secret_key = ""
        if 'aws_region' not in st.session_state:
            st.session_state.aws_region = "us-east-1"
        
        # Credential input fields
        access_key = st.text_input(
            "AWS Access Key ID",
            value=st.session_state.aws_access_key,
            type="password",
            help="Your AWS Access Key ID"
        )
        st.session_state.aws_access_key = access_key
        
        secret_key = st.text_input(
            "AWS Secret Access Key",
            value=st.session_state.aws_secret_key,
            type="password",
            help="Your AWS Secret Access Key"
        )
        st.session_state.aws_secret_key = secret_key
        
        region = st.selectbox(
            "AWS Region",
            ["us-east-1", "us-west-2", "eu-west-1", "ap-southeast-1", "ap-northeast-1"],
            index=0,
            help="AWS region for Cost Explorer"
        )
        st.session_state.aws_region = region
        
        # Validate credentials button
        if st.button("✅ Validate & Connect", use_container_width=True):
            if access_key and secret_key:
                is_valid, message = check_aws_credentials(access_key, secret_key, region)
                if is_valid:
                    st.session_state.credentials_valid = True
                    st.success(f"✅ Connected! {message}")
                else:
                    st.session_state.credentials_valid = False
                    st.error(f"❌ Connection failed: {message}")
            else:
                st.warning("⚠️ Please enter both Access Key and Secret Key")
        
        # Check if credentials are provided
        if not access_key or not secret_key:
            st.warning("""
            ⚠️ **AWS Credentials Required**
            
            Please provide your AWS credentials:
            1. Enter your **AWS Access Key ID**
            2. Enter your **AWS Secret Access Key**
            3. Select your **AWS Region**
            4. Click **Validate & Connect**
            
            You can find your credentials at:
            https://console.aws.amazon.com/iam/home#/security_credentials
            """)
            return
        
        # Validate credentials before proceeding
        if 'credentials_valid' not in st.session_state:
            st.session_state.credentials_valid = False
        
        if not st.session_state.credentials_valid:
            st.error("❌ Please validate your AWS credentials first")
            return
        
        st.success("✅ AWS Credentials Connected")
        
        # Date range selection
        st.subheader("📅 Date Range")
        date_range = st.radio(
            "Select date range:",
            ["Last 30 Days", "Current Month", "Last Month", "Custom"],
            help="Choose the period for cost analysis"
        )
        
        if date_range == "Last 30 Days":
            start_date, end_date = get_last_30_days()
        elif date_range == "Current Month":
            start_date, end_date = get_current_month()
        elif date_range == "Last Month":
            start_date, end_date = get_last_month()
        else:
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date", value=get_last_30_days()[0])
            with col2:
                end_date = st.date_input("End Date", value=get_last_30_days()[1])
        
        # Budget configuration
        st.subheader("💵 Budget Settings")
        monthly_budget = st.number_input(
            "Monthly Budget ($)",
            value=MONTHLY_BUDGET,
            min_value=0.0,
            step=100.0,
            help="Set your monthly budget for alerts"
        )
        
        alert_threshold = st.slider(
            "Alert Threshold (%)",
            min_value=0,
            max_value=100,
            value=int(ALERT_THRESHOLD),
            help="Alert when this % of budget is used"
        )
        
        st.info("""
        **💡 Budget Tips:**
        - Set realistic budgets based on your usage
        - Monitor daily trends to catch anomalies
        - Review service breakdown for optimization
        - Enable AWS budgets for additional alerts
        """)
    
    # Main content
    today = datetime.now()
    
    # Get CE client with user-provided credentials
    ce_client = get_ce_client(access_key, secret_key, region)
    
    if not ce_client.connection_status:
        st.error("❌ Unable to connect to AWS. Please check your credentials and try again.")
        return
    
    # Display account info
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"**Account ID:** `{ce_client.account_id}`")
    with col2:
        st.write(f"**Last Updated:** {today.strftime('%Y-%m-%d %H:%M:%S')}")
    
    st.divider()
    
    # Budget alerts
    current_month_start, current_month_end = get_current_month()
    display_alerts(ce_client, current_month_start, current_month_end, today)
    
    st.divider()
    
    # Main metrics
    st.subheader("📊 Key Metrics")
    
    # Fetch data
    with st.spinner("Fetching AWS billing data..."):
        total_cost = ce_client.get_total_cost(start_date, end_date)
        df_service_costs = ce_client.get_service_costs(start_date, end_date)
        df_daily = ce_client.get_daily_costs(start_date, end_date)
        df_region = ce_client.get_region_costs(start_date, end_date)
        df_cost_trends = ce_client.get_cost_and_usage(start_date, end_date)
    
    # Top metrics
    metric_cols = st.columns(4)
    
    with metric_cols[0]:
        st.metric(
            "Total Cost",
            format_currency(total_cost),
            help=f"Total cost from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
        )
    
    if df_daily is not None and not df_daily.empty:
        with metric_cols[1]:
            avg_daily = df_daily['Cost'].mean()
            st.metric("Avg Daily Cost", format_currency(avg_daily))
        
        with metric_cols[2]:
            max_daily = df_daily['Cost'].max()
            st.metric("Max Daily Cost", format_currency(max_daily))
        
        with metric_cols[3]:
            min_daily = df_daily['Cost'].min()
            st.metric("Min Daily Cost", format_currency(min_daily))
    
    st.divider()
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["Services", "Daily Trends", "Regions", "Budget Analysis"])
    
    with tab1:
        display_service_breakdown(df_service_costs)
    
    with tab2:
        display_daily_trends(df_daily)
    
    with tab3:
        display_region_breakdown(df_region)
    
    with tab4:
        st.subheader("📈 Budget Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            current_month_cost = ce_client.get_total_cost(current_month_start, current_month_end)
            fig = create_budget_gauge(current_month_cost, monthly_budget, "Monthly Budget")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if df_daily is not None and not df_daily.empty:
                today_cost = df_daily[df_daily['Date'].dt.date == today.date()]['Cost'].sum()
            else:
                today_cost = 0
            
            fig = create_budget_gauge(today_cost, DAILY_BUDGET, "Daily Budget")
            st.plotly_chart(fig, use_container_width=True)
        
        # Cost projections
        st.write("### 📊 Cost Projections")
        
        if current_month_start.month == today.month:
            days_in_month = (
                datetime(today.year, today.month + 1, 1) - datetime(today.year, today.month, 1)
            ).days if today.month < 12 else (
                datetime(today.year + 1, 1, 1) - datetime(today.year, 12, 1)
            ).days
            
            days_passed = today.day
            projected_cost = (current_month_cost / days_passed) * days_in_month if days_passed > 0 else 0
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Days Passed", days_passed)
            with col2:
                st.metric("Projected Month Cost", format_currency(projected_cost))
            with col3:
                if projected_cost > monthly_budget:
                    variance = projected_cost - monthly_budget
                    st.metric("Budget Variance", format_currency(variance), delta="⚠️ Over Budget")
                else:
                    variance = monthly_budget - projected_cost
                    st.metric("Budget Remaining", format_currency(variance), delta="✅ Under Budget")
    
    st.divider()
    
    # Footer
    st.markdown("""
    ---
    **AWS Cost Explorer Dashboard** | Built with Streamlit, Boto3, and AWS Cost Explorer API
    """)


if __name__ == "__main__":
    main()
