import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import json

np.random.seed(42)
random.seed(42)

# Generate Products
product_categories = [
    'Electronics', 'Fashion', 'Home & Kitchen', 'Books', 'Sports', 
    'Toys', 'Beauty', 'Automotive', 'Health', 'Groceries'
]

products_data = []
for i in range(200):
    category = random.choice(product_categories)
    products_data.append({
        'product_id': f'PROD{i+1:04d}',
        'category': category,
        'product_name': f'{category} Product {i+1}',
        'price': round(random.uniform(10, 500), 2),
        'weight_g': random.randint(50, 5000),
        'description': f'High quality {category.lower()} product with excellent features'
    })

products_df = pd.DataFrame(products_data)
products_df.to_csv('/app/data/products.csv', index=False)

# Generate Customers
cities = ['São Paulo', 'Rio de Janeiro', 'Brasília', 'Salvador', 'Fortaleza', 
          'Belo Horizonte', 'Manaus', 'Curitiba', 'Recife', 'Porto Alegre']
states = ['SP', 'RJ', 'DF', 'BA', 'CE', 'MG', 'AM', 'PR', 'PE', 'RS']

customers_data = []
for i in range(500):
    idx = random.randint(0, len(cities)-1)
    customers_data.append({
        'customer_id': f'CUST{i+1:05d}',
        'customer_unique_id': f'U{i+1:05d}',
        'customer_city': cities[idx],
        'customer_state': states[idx],
        'customer_zip_code_prefix': random.randint(10000, 99999)
    })

customers_df = pd.DataFrame(customers_data)
customers_df.to_csv('/app/data/customers.csv', index=False)

# Generate Orders
start_date = datetime(2023, 1, 1)
end_date = datetime(2024, 12, 31)

orders_data = []
for i in range(1000):
    order_date = start_date + timedelta(days=random.randint(0, (end_date-start_date).days))
    purchase_timestamp = order_date
    approved_at = order_date + timedelta(hours=random.randint(1, 48))
    delivered_carrier_date = approved_at + timedelta(days=random.randint(1, 3))
    delivered_customer_date = delivered_carrier_date + timedelta(days=random.randint(2, 15))
    estimated_delivery = delivered_carrier_date + timedelta(days=random.randint(7, 30))
    
    status_choices = ['delivered', 'delivered', 'delivered', 'shipped', 'processing', 'canceled']
    status = random.choice(status_choices)
    
    orders_data.append({
        'order_id': f'ORD{i+1:06d}',
        'customer_id': f'CUST{random.randint(1, 500):05d}',
        'order_status': status,
        'order_purchase_timestamp': purchase_timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        'order_approved_at': approved_at.strftime('%Y-%m-%d %H:%M:%S'),
        'order_delivered_carrier_date': delivered_carrier_date.strftime('%Y-%m-%d %H:%M:%S') if status != 'processing' else None,
        'order_delivered_customer_date': delivered_customer_date.strftime('%Y-%m-%d %H:%M:%S') if status == 'delivered' else None,
        'order_estimated_delivery_date': estimated_delivery.strftime('%Y-%m-%d %H:%M:%S')
    })

orders_df = pd.DataFrame(orders_data)
orders_df.to_csv('/app/data/orders.csv', index=False)

# Generate Order Items
order_items_data = []
for i, order in enumerate(orders_data):
    num_items = random.randint(1, 5)
    for j in range(num_items):
        product_id = f'PROD{random.randint(1, 200):04d}'
        order_items_data.append({
            'order_id': order['order_id'],
            'order_item_id': j + 1,
            'product_id': product_id,
            'seller_id': f'SELL{random.randint(1, 50):03d}',
            'price': round(random.uniform(15, 400), 2),
            'freight_value': round(random.uniform(5, 30), 2)
        })

order_items_df = pd.DataFrame(order_items_data)
order_items_df.to_csv('/app/data/order_items.csv', index=False)

# Generate Reviews
reviews_data = []
for order in orders_data:
    if order['order_status'] == 'delivered' and random.random() > 0.3:
        score = random.choices([1, 2, 3, 4, 5], weights=[5, 10, 15, 30, 40])[0]
        comments = [
            'Great product! Fast delivery.',
            'Good quality, as described.',
            'Average product, could be better.',
            'Not satisfied with the quality.',
            'Excellent! Will buy again.',
            'Product arrived damaged.',
            'Perfect! Exceeded expectations.',
            'Delivery was slow but product is good.',
        ]
        reviews_data.append({
            'review_id': f'REV{len(reviews_data)+1:06d}',
            'order_id': order['order_id'],
            'review_score': score,
            'review_comment_title': 'Review' if score >= 3 else 'Complaint',
            'review_comment_message': random.choice(comments),
            'review_creation_date': order['order_delivered_customer_date'],
            'review_answer_timestamp': order['order_delivered_customer_date']
        })

reviews_df = pd.DataFrame(reviews_data)
reviews_df.to_csv('/app/data/reviews.csv', index=False)

print('✅ Generated data files successfully!')
print(f'Products: {len(products_df)}')
print(f'Customers: {len(customers_df)}')
print(f'Orders: {len(orders_df)}')
print(f'Order Items: {len(order_items_df)}')
print(f'Reviews: {len(reviews_df)}')
