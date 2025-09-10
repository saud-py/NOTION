#!/usr/bin/env python3
"""
Simplified Advanced Features Runner
Runs the advanced e-commerce data platform features without requiring Docker/Terraform
"""

import os
import sys
import subprocess
import json
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from pathlib import Path

def print_status(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_header(message):
    print(f"\n🚀 {message}")

def run_customer_segmentation():
    """Run customer segmentation analysis locally"""
    print_header("Running Customer Segmentation Analysis")
    
    try:
        # Load sample data
        customers_df = pd.read_csv('data/customers.csv')
        orders_df = pd.read_csv('data/orders.csv')
        
        # Convert order_date to datetime
        orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
        
        # Calculate RFM metrics
        current_date = orders_df['order_date'].max()
        
        rfm = orders_df.groupby('customer_id').agg({
            'order_date': lambda x: (current_date - x.max()).days,  # Recency
            'order_id': 'count',  # Frequency
            'total_amount': 'sum'  # Monetary
        }).reset_index()
        
        rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']
        
        # Create RFM scores
        rfm['r_score'] = pd.qcut(rfm['recency'], 5, labels=[5,4,3,2,1])
        rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])
        rfm['m_score'] = pd.qcut(rfm['monetary'], 5, labels=[1,2,3,4,5])
        
        # Combine scores
        rfm['rfm_score'] = rfm['r_score'].astype(str) + rfm['f_score'].astype(str) + rfm['m_score'].astype(str)
        
        # Customer segmentation
        def segment_customers(row):
            if row['rfm_score'] in ['555', '554', '544', '545', '454', '455', '445']:
                return 'Champions'
            elif row['rfm_score'] in ['543', '444', '435', '355', '354', '345', '344', '335']:
                return 'Loyal Customers'
            elif row['rfm_score'] in ['512', '511', '422', '421', '412', '411', '311']:
                return 'Potential Loyalists'
            elif row['rfm_score'] in ['533', '532', '531', '523', '522', '521', '515', '514', '513', '425', '424', '413', '414', '415', '315', '314', '313']:
                return 'New Customers'
            elif row['rfm_score'] in ['155', '154', '144', '214', '215', '115', '114']:
                return 'At Risk'
            else:
                return 'Others'
        
        rfm['segment'] = rfm.apply(segment_customers, axis=1)
        
        # Save results
        os.makedirs('output', exist_ok=True)
        rfm.to_csv('output/customer_segments.csv', index=False)
        
        # Print summary
        segment_summary = rfm['segment'].value_counts()
        print_status("Customer Segmentation Complete:")
        for segment, count in segment_summary.items():
            print(f"  {segment}: {count} customers")
        
        return segment_summary.to_dict()
        
    except Exception as e:
        print_error(f"Customer segmentation failed: {str(e)}")
        return {}

def run_product_analysis():
    """Run product performance analysis"""
    print_header("Running Product Performance Analysis")
    
    try:
        # Load data
        products_df = pd.read_csv('data/products.csv')
        orders_df = pd.read_csv('data/orders.csv')
        
        # Product performance metrics
        product_metrics = orders_df.groupby('product_id').agg({
            'order_id': 'count',  # Total orders
            'total_amount': ['sum', 'mean'],  # Revenue and avg order value
            'quantity': 'sum'  # Total quantity sold
        }).reset_index()
        
        # Flatten column names
        product_metrics.columns = ['product_id', 'total_orders', 'total_revenue', 'avg_order_value', 'total_quantity']
        
        # Merge with product details
        product_analysis = products_df.merge(product_metrics, on='product_id', how='left')
        product_analysis = product_analysis.fillna(0)
        
        # Calculate performance scores
        product_analysis['revenue_rank'] = product_analysis['total_revenue'].rank(ascending=False)
        product_analysis['performance_score'] = product_analysis['revenue_rank']
        
        # Categorize products
        def categorize_product(row):
            if row['performance_score'] <= 10:
                return 'Top Performers'
            elif row['performance_score'] <= 30:
                return 'Good Performers'
            elif row['performance_score'] <= 60:
                return 'Average Performers'
            else:
                return 'Underperformers'
        
        product_analysis['category'] = product_analysis.apply(categorize_product, axis=1)
        
        # Save results
        product_analysis.to_csv('output/product_performance.csv', index=False)
        
        # Summary
        category_summary = product_analysis['category'].value_counts()
        print_status("Product Performance Analysis Complete:")
        for category, count in category_summary.items():
            print(f"  {category}: {count} products")
        
        return category_summary.to_dict()
        
    except Exception as e:
        print_error(f"Product analysis failed: {str(e)}")
        return {}

def run_sales_forecasting():
    """Generate sales forecasts"""
    print_header("Running Sales Forecasting")
    
    try:
        # Load orders data
        orders_df = pd.read_csv('data/orders.csv')
        
        # Convert to datetime and create daily sales
        orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
        daily_sales = orders_df.groupby('order_date')['total_amount'].sum().reset_index()
        daily_sales = daily_sales.sort_values('order_date')
        
        # Simple moving average forecast (7-day window)
        daily_sales['ma_7'] = daily_sales['total_amount'].rolling(window=7).mean()
        
        # Generate next 7 days forecast
        last_date = daily_sales['order_date'].max()
        forecast_dates = pd.date_range(start=last_date + timedelta(days=1), periods=7)
        
        # Use last 7-day average as forecast
        forecast_value = daily_sales['ma_7'].iloc[-1] if not daily_sales['ma_7'].isna().all() else daily_sales['total_amount'].mean()
        
        forecast_df = pd.DataFrame({
            'forecast_date': forecast_dates,
            'forecasted_sales': [forecast_value] * 7,
            'forecast_type': 'moving_average_7d'
        })
        
        # Save forecast
        forecast_df.to_csv('output/sales_forecast.csv', index=False)
        
        print_status(f"Sales Forecast Generated: Next 7 days avg ${forecast_value:.2f}/day")
        
        return {'forecast_value': forecast_value, 'forecast_days': 7}
        
    except Exception as e:
        print_error(f"Sales forecasting failed: {str(e)}")
        return {}

def run_data_quality_checks():
    """Run data quality checks"""
    print_header("Running Data Quality Checks")
    
    try:
        files_to_check = ['customers.csv', 'products.csv', 'orders.csv', 'events.csv']
        quality_report = {
            'timestamp': datetime.now().isoformat(),
            'checks': {},
            'overall_status': 'PASS'
        }
        
        for file in files_to_check:
            file_path = f'data/{file}'
            if os.path.exists(file_path):
                df = pd.read_csv(file_path)
                
                # Basic quality checks
                checks = {
                    'record_count': len(df),
                    'null_percentage': (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
                    'duplicate_rows': df.duplicated().sum(),
                    'status': 'PASS'
                }
                
                # Set status based on thresholds
                if checks['null_percentage'] > 10 or checks['duplicate_rows'] > len(df) * 0.05:
                    checks['status'] = 'FAIL'
                    quality_report['overall_status'] = 'FAIL'
                
                quality_report['checks'][file] = checks
                
                print_status(f"{file}: {checks['record_count']} records, {checks['null_percentage']:.1f}% nulls, {checks['duplicate_rows']} duplicates")
            else:
                print_error(f"File not found: {file_path}")
                quality_report['overall_status'] = 'FAIL'
        
        # Save quality report
        with open('output/quality_report.json', 'w') as f:
            json.dump(quality_report, f, indent=2)
        
        print_status(f"Data Quality Check Complete: {quality_report['overall_status']}")
        
        return quality_report
        
    except Exception as e:
        print_error(f"Data quality checks failed: {str(e)}")
        return {}

def generate_business_insights(customer_segments, product_performance, sales_forecast, quality_report):
    """Generate comprehensive business insights"""
    print_header("Generating Business Insights")
    
    insights = {
        'report_date': datetime.now().isoformat(),
        'customer_segments': customer_segments,
        'product_performance': product_performance,
        'sales_forecast': sales_forecast,
        'data_quality': quality_report,
        'summary': {
            'total_customers_segmented': sum(customer_segments.values()) if customer_segments else 0,
            'top_customer_segment': max(customer_segments, key=customer_segments.get) if customer_segments else 'N/A',
            'products_analyzed': sum(product_performance.values()) if product_performance else 0,
            'forecast_generated': sales_forecast.get('forecast_days', 0),
            'data_quality_status': quality_report.get('overall_status', 'UNKNOWN')
        }
    }
    
    # Save insights report
    with open('output/business_insights.json', 'w') as f:
        json.dump(insights, f, indent=2)
    
    print_status("Business Insights Report Generated:")
    print(f"  📊 Data Quality: {insights['summary']['data_quality_status']}")
    print(f"  👥 Customers Segmented: {insights['summary']['total_customers_segmented']}")
    print(f"  🏆 Top Segment: {insights['summary']['top_customer_segment']}")
    print(f"  📦 Products Analyzed: {insights['summary']['products_analyzed']}")
    print(f"  📈 Forecast Period: {insights['summary']['forecast_generated']} days")
    
    return insights

def main():
    """Main execution function"""
    print_header("Advanced E-commerce Data Platform - Local Execution")
    
    # Check if data files exist
    required_files = ['data/customers.csv', 'data/products.csv', 'data/orders.csv', 'data/events.csv']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print_error(f"Missing required data files: {missing_files}")
        print("Please ensure sample data files are in the 'data/' directory")
        return
    
    # Run all advanced features
    customer_segments = run_customer_segmentation()
    product_performance = run_product_analysis()
    sales_forecast = run_sales_forecasting()
    quality_report = run_data_quality_checks()
    
    # Generate final insights
    insights = generate_business_insights(customer_segments, product_performance, sales_forecast, quality_report)
    
    print_header("Advanced Features Execution Complete! 🎉")
    print("\n📁 Output files generated in 'output/' directory:")
    print("  • customer_segments.csv - Customer RFM segmentation")
    print("  • product_performance.csv - Product analysis results")
    print("  • sales_forecast.csv - Sales forecasting data")
    print("  • quality_report.json - Data quality assessment")
    print("  • business_insights.json - Comprehensive business insights")
    
    print("\n🎯 Key Insights:")
    if insights['summary']['total_customers_segmented'] > 0:
        print(f"  • {insights['summary']['total_customers_segmented']} customers segmented")
        print(f"  • Top customer segment: {insights['summary']['top_customer_segment']}")
    if insights['summary']['products_analyzed'] > 0:
        print(f"  • {insights['summary']['products_analyzed']} products analyzed")
    if insights['summary']['forecast_generated'] > 0:
        print(f"  • {insights['summary']['forecast_generated']}-day sales forecast generated")
    print(f"  • Data quality status: {insights['summary']['data_quality_status']}")

if __name__ == "__main__":
    main()