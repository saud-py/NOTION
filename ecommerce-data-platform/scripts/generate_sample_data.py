#!/usr/bin/env python3
"""
Generate sample e-commerce data for testing the data pipeline.
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import random
import os

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_customers(num_customers=1000):
    """Generate sample customer data."""
    first_names = ['John', 'Jane', 'Mike', 'Sarah', 'David', 'Lisa', 'Chris', 'Emma', 'Alex', 'Maria']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
    cities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose']
    states = ['NY', 'CA', 'IL', 'TX', 'AZ', 'PA', 'TX', 'CA', 'TX', 'CA']
    
    customers = []
    for i in range(1, num_customers + 1):
        customer = {
            'customer_id': f'CUST_{i:06d}',
            'first_name': random.choice(first_names),
            'last_name': random.choice(last_names),
            'email': f'customer{i}@email.com',
            'registration_date': (datetime.now() - timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d'),
            'city': random.choice(cities),
            'state': random.choice(states),
            'country': 'USA'
        }
        customers.append(customer)
    
    return pd.DataFrame(customers)

def generate_products(num_products=500):
    """Generate sample product data."""
    categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 'Beauty', 'Toys', 'Automotive']
    product_names = [
        'Wireless Headphones', 'Cotton T-Shirt', 'Mystery Novel', 'Garden Hose', 'Basketball',
        'Face Cream', 'Building Blocks', 'Car Charger', 'Laptop Stand', 'Running Shoes'
    ]
    
    products = []
    for i in range(1, num_products + 1):
        product = {
            'product_id': f'PROD_{i:06d}',
            'product_name': f'{random.choice(product_names)} {i}',
            'category': random.choice(categories),
            'price': round(random.uniform(10.0, 500.0), 2),
            'stock_quantity': random.randint(0, 1000),
            'supplier_id': f'SUP_{random.randint(1, 50):03d}'
        }
        products.append(product)
    
    return pd.DataFrame(products)

def generate_orders(customers_df, products_df, num_orders=2000):
    """Generate sample order data."""
    statuses = ['pending', 'completed', 'cancelled']
    status_weights = [0.1, 0.8, 0.1]  # Most orders are completed
    
    orders = []
    for i in range(1, num_orders + 1):
        customer_id = random.choice(customers_df['customer_id'].tolist())
        product_id = random.choice(products_df['product_id'].tolist())
        product_price = products_df[products_df['product_id'] == product_id]['price'].iloc[0]
        
        order = {
            'order_id': f'ORD_{i:08d}',
            'customer_id': customer_id,
            'product_id': product_id,
            'quantity': random.randint(1, 5),
            'price': product_price,
            'order_date': (datetime.now() - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d %H:%M:%S'),
            'status': random.choices(statuses, weights=status_weights)[0]
        }
        orders.append(order)
    
    return pd.DataFrame(orders)

def generate_events(customers_df, products_df, num_events=5000):
    """Generate sample streaming event data."""
    event_types = ['page_view', 'add_to_cart', 'purchase', 'remove_from_cart']
    event_weights = [0.6, 0.2, 0.1, 0.1]
    
    events = []
    for i in range(1, num_events + 1):
        customer_id = random.choice(customers_df['customer_id'].tolist())
        event_type = random.choices(event_types, weights=event_weights)[0]
        
        event = {
            'event_id': f'EVT_{i:08d}',
            'customer_id': customer_id,
            'event_type': event_type,
            'product_id': random.choice(products_df['product_id'].tolist()) if event_type != 'page_view' else None,
            'timestamp': (datetime.now() - timedelta(minutes=random.randint(0, 1440))).isoformat(),
            'session_id': f'SESS_{random.randint(1, 1000):06d}'
        }
        events.append(event)
    
    return events

def main():
    """Generate all sample data files."""
    print("Generating sample e-commerce data...")
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Generate data
    print("Generating customers...")
    customers_df = generate_customers(1000)
    customers_df.to_csv('data/customers.csv', index=False)
    
    print("Generating products...")
    products_df = generate_products(500)
    products_df.to_csv('data/products.csv', index=False)
    
    print("Generating orders...")
    orders_df = generate_orders(customers_df, products_df, 2000)
    orders_df.to_csv('data/orders.csv', index=False)
    
    print("Generating events...")
    events = generate_events(customers_df, products_df, 5000)
    with open('data/events.json', 'w') as f:
        for event in events:
            f.write(json.dumps(event) + '\n')
    
    print("Sample data generation complete!")
    print(f"Generated:")
    print(f"  - {len(customers_df)} customers")
    print(f"  - {len(products_df)} products") 
    print(f"  - {len(orders_df)} orders")
    print(f"  - {len(events)} events")

if __name__ == "__main__":
    main()