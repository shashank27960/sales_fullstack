import asyncio
import pandas as pd
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent / 'backend'
load_dotenv(ROOT_DIR / '.env')

async def load_data():
    # Connect to MongoDB
    mongo_url = os.environ['MONGO_URL']
    db_name = os.environ['DB_NAME']
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Load CSV files
    data_dir = Path('/app/data')
    
    collections_to_load = {
        'products': 'products.csv',
        'customers': 'customers.csv',
        'orders': 'orders.csv',
        'order_items': 'order_items.csv',
        'reviews': 'reviews.csv'
    }
    
    for collection_name, filename in collections_to_load.items():
        filepath = data_dir / filename
        if filepath.exists():
            df = pd.read_csv(filepath)
            # Convert to dict and handle NaN values
            records = df.where(pd.notnull(df), None).to_dict('records')
            
            # Drop existing collection
            await db[collection_name].drop()
            
            # Insert new data
            if records:
                await db[collection_name].insert_many(records)
                print(f'✅ Loaded {len(records)} records into {collection_name}')
        else:
            print(f'⚠️  File not found: {filename}')
    
    client.close()
    print('\n✅ Data loading complete!')

if __name__ == '__main__':
    asyncio.run(load_data())
