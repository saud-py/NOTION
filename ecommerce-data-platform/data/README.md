# Sample Data

This directory contains sample e-commerce data for testing the pipeline.

## Data Structure

### orders.csv
- order_id: Unique order identifier
- customer_id: Customer identifier
- product_id: Product identifier
- quantity: Number of items ordered
- price: Price per item
- order_date: Date of order
- status: Order status (pending, completed, cancelled)

### customers.csv
- customer_id: Unique customer identifier
- first_name: Customer first name
- last_name: Customer last name
- email: Customer email
- registration_date: Account creation date
- city: Customer city
- state: Customer state
- country: Customer country

### products.csv
- product_id: Unique product identifier
- product_name: Product name
- category: Product category
- price: Product price
- stock_quantity: Available inventory
- supplier_id: Supplier identifier

### events.json
Real-time event data (streaming):
- event_id: Unique event identifier
- customer_id: Customer identifier
- event_type: Type of event (page_view, add_to_cart, purchase)
- product_id: Product identifier (if applicable)
- timestamp: Event timestamp
- session_id: User session identifier