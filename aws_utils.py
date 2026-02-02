import boto3
import pandas as pd
from datetime import datetime, timedelta
import streamlit as st
from botocore.exceptions import ClientError, NoCredentialsError
import os


class AWSCostExplorer:
    """AWS Cost Explorer utility class for fetching billing data"""
    
    def __init__(self, region='us-east-1', access_key=None, secret_key=None):
        """Initialize AWS Cost Explorer client
        
        Args:
            region: AWS region
            access_key: AWS Access Key ID (optional, uses env var if not provided)
            secret_key: AWS Secret Access Key (optional, uses env var if not provided)
        """
        try:
            # Create client with provided credentials or use default credentials
            if access_key and secret_key:
                self.ce_client = boto3.client(
                    'ce',
                    region_name=region,
                    aws_access_key_id=access_key,
                    aws_secret_access_key=secret_key
                )
                self.sts_client = boto3.client(
                    'sts',
                    region_name=region,
                    aws_access_key_id=access_key,
                    aws_secret_access_key=secret_key
                )
            else:
                # Try to create client with available credentials
                self.ce_client = boto3.client('ce', region_name=region)
                self.sts_client = boto3.client('sts', region_name=region)
            
            self.account_id = self.sts_client.get_caller_identity()['Account']
            self.connection_status = True
        except NoCredentialsError:
            st.error("❌ AWS credentials not found. Please configure AWS credentials.")
            self.connection_status = False
        except Exception as e:
            st.error(f"❌ Error connecting to AWS: {str(e)}")
            self.connection_status = False
    
    def get_cost_and_usage(self, start_date, end_date, granularity='MONTHLY', metrics=['UnblendedCost']):
        """
        Fetch cost and usage data from AWS Cost Explorer
        
        Args:
            start_date: Start date (datetime object)
            end_date: End date (datetime object)
            granularity: DAILY, MONTHLY, or HOURLY
            metrics: List of metrics to retrieve
        
        Returns:
            DataFrame with cost data
        """
        if not self.connection_status:
            return None
        
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity=granularity,
                Metrics=metrics,
                GroupBy=[
                    {
                        'Type': 'DIMENSION',
                        'Key': 'SERVICE'
                    }
                ]
            )
            
            # Parse response into DataFrame
            data = []
            for result in response['ResultsByTime']:
                time_period = result['TimePeriod']['Start']
                for group in result['Groups']:
                    service = group['Keys'][0]
                    cost = float(group['Metrics']['UnblendedCost']['Amount'])
                    data.append({
                        'Date': time_period,
                        'Service': service,
                        'Cost': cost
                    })
            
            df = pd.DataFrame(data)
            if not df.empty:
                df['Date'] = pd.to_datetime(df['Date'])
            return df
        
        except ClientError as e:
            st.error(f"❌ AWS API Error: {e.response['Error']['Message']}")
            return None
        except Exception as e:
            st.error(f"❌ Error fetching cost data: {str(e)}")
            return None
    
    def get_daily_costs(self, start_date, end_date):
        """Get daily cost breakdown"""
        if not self.connection_status:
            return None
        
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity='DAILY',
                Metrics=['UnblendedCost']
            )
            
            data = []
            for result in response['ResultsByTime']:
                time_period = result['TimePeriod']['Start']
                cost = float(result['Total']['UnblendedCost']['Amount'])
                data.append({
                    'Date': time_period,
                    'Cost': cost
                })
            
            df = pd.DataFrame(data)
            if not df.empty:
                df['Date'] = pd.to_datetime(df['Date'])
            return df
        
        except Exception as e:
            st.error(f"❌ Error fetching daily costs: {str(e)}")
            return None
    
    def get_service_costs(self, start_date, end_date):
        """Get cost breakdown by service"""
        if not self.connection_status:
            return None
        
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity='MONTHLY',
                Metrics=['UnblendedCost'],
                GroupBy=[
                    {
                        'Type': 'DIMENSION',
                        'Key': 'SERVICE'
                    }
                ]
            )
            
            data = []
            for result in response['ResultsByTime']:
                for group in result['Groups']:
                    service = group['Keys'][0]
                    cost = float(group['Metrics']['UnblendedCost']['Amount'])
                    data.append({
                        'Service': service,
                        'Cost': cost
                    })
            
            if not data:
                return None
            
            df = pd.DataFrame(data)
            if df.empty:
                return None
            
            df = df.groupby('Service')['Cost'].sum().reset_index()
            df = df.sort_values('Cost', ascending=False)
            return df
        
        except Exception as e:
            st.error(f"❌ Error fetching service costs: {str(e)}")
            return None
    
    def get_region_costs(self, start_date, end_date):
        """Get cost breakdown by region"""
        if not self.connection_status:
            return None
        
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity='MONTHLY',
                Metrics=['UnblendedCost'],
                GroupBy=[
                    {
                        'Type': 'DIMENSION',
                        'Key': 'REGION'
                    }
                ]
            )
            
            data = []
            for result in response['ResultsByTime']:
                for group in result['Groups']:
                    region = group['Keys'][0] if group['Keys'][0] else 'Not Specified'
                    cost = float(group['Metrics']['UnblendedCost']['Amount'])
                    data.append({
                        'Region': region,
                        'Cost': cost
                    })
            
            if not data:
                return None
            
            df = pd.DataFrame(data)
            if df.empty:
                return None
            
            df = df.groupby('Region')['Cost'].sum().reset_index()
            df = df.sort_values('Cost', ascending=False)
            return df
        
        except Exception as e:
            st.error(f"❌ Error fetching region costs: {str(e)}")
            return None
    
    def get_total_cost(self, start_date, end_date):
        """Get total cost for the period"""
        if not self.connection_status:
            return 0.0
        
        try:
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity='MONTHLY',
                Metrics=['UnblendedCost']
            )
            
            total_cost = 0.0
            for result in response['ResultsByTime']:
                cost = float(result['Total']['UnblendedCost']['Amount'])
                total_cost += cost
            
            return total_cost
        
        except Exception as e:
            st.error(f"❌ Error fetching total cost: {str(e)}")
            return 0.0


def check_aws_credentials(access_key=None, secret_key=None, region='us-east-1'):
    """Check if AWS credentials are valid
    
    Args:
        access_key: AWS Access Key ID (optional)
        secret_key: AWS Secret Access Key (optional)
        region: AWS region
    
    Returns:
        Tuple (bool, str): (is_valid, message)
    """
    try:
        if access_key and secret_key:
            sts = boto3.client(
                'sts',
                region_name=region,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )
        else:
            sts = boto3.client('sts')
        
        identity = sts.get_caller_identity()
        account_id = identity['Account']
        arn = identity['Arn']
        return True, f"Account: {account_id} | ARN: {arn}"
    except NoCredentialsError:
        return False, "No credentials found"
    except Exception as e:
        return False, str(e)
