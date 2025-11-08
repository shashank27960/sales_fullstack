from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import json
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# LLM Configuration
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Models
class ChatMessage(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    data: Optional[Dict[str, Any]] = None
    visualization: Optional[str] = None

class SessionCreate(BaseModel):
    session_name: Optional[str] = "New Chat"

class SessionResponse(BaseModel):
    session_id: str
    session_name: str
    created_at: str
    message_count: int

# Agent System
class DataAgent:
    """Agent for querying e-commerce data"""
    
    def __init__(self, db):
        self.db = db
    
    async def get_schema_info(self):
        """Get information about available collections and their fields"""
        collections = await self.db.list_collection_names()
        schema = {}
        
        for coll_name in collections:
            if coll_name not in ['sessions', 'chat_history']:
                sample = await self.db[coll_name].find_one()
                if sample:
                    schema[coll_name] = list(sample.keys())
        
        return schema
    
    async def execute_query(self, query_intent: str, llm_chat: LlmChat):
        """Execute data query based on intent"""
        schema = await self.get_schema_info()
        
        # Create a detailed prompt for the LLM to generate MongoDB query
        system_msg = f"""You are a data analyst assistant. Your job is to help query e-commerce data.
        
Available collections and their fields:
{json.dumps(schema, indent=2)}

You can perform aggregations, filtering, sorting, and joining data.
Provide clear, concise answers with relevant data insights.

When answering:
1. Identify which collection(s) to query
2. Determine what aggregations or filters are needed
3. Provide insights in a conversational way
4. Include relevant numbers and statistics"""
        
        # Query the data based on intent keywords
        result_data = {}
        
        # Simple keyword-based routing (can be enhanced with LLM-based classification)
        if any(word in query_intent.lower() for word in ['product', 'category', 'categories']):
            products = await self.db.products.find({}, {'_id': 0}).to_list(1000)
            result_data['products'] = products[:10]  # Limit results
            
            # Get category statistics
            pipeline = [
                {'$group': {'_id': '$category', 'count': {'$sum': 1}, 'avg_price': {'$avg': '$price'}}},
                {'$sort': {'count': -1}}
            ]
            categories = await self.db.products.aggregate(pipeline).to_list(100)
            result_data['category_stats'] = categories
        
        if any(word in query_intent.lower() for word in ['order', 'orders', 'sales']):
            orders = await self.db.orders.find({}, {'_id': 0}).limit(10).to_list(10)
            result_data['sample_orders'] = orders
            
            # Order statistics
            pipeline = [
                {'$group': {'_id': '$order_status', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}}
            ]
            order_stats = await self.db.orders.aggregate(pipeline).to_list(100)
            result_data['order_stats'] = order_stats
        
        if any(word in query_intent.lower() for word in ['review', 'rating', 'feedback']):
            reviews = await self.db.reviews.find({}, {'_id': 0}).limit(10).to_list(10)
            result_data['sample_reviews'] = reviews
            
            # Rating statistics
            pipeline = [
                {'$group': {'_id': '$review_score', 'count': {'$sum': 1}}},
                {'$sort': {'_id': -1}}
            ]
            rating_stats = await self.db.reviews.aggregate(pipeline).to_list(100)
            result_data['rating_stats'] = rating_stats
        
        if any(word in query_intent.lower() for word in ['customer', 'customers', 'location']):
            pipeline = [
                {'$group': {'_id': '$customer_city', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}},
                {'$limit': 10}
            ]
            city_stats = await self.db.customers.aggregate(pipeline).to_list(100)
            result_data['top_cities'] = city_stats
        
        # If no specific data was found, get overview
        if not result_data:
            total_products = await self.db.products.count_documents({})
            total_orders = await self.db.orders.count_documents({})
            total_customers = await self.db.customers.count_documents({})
            total_reviews = await self.db.reviews.count_documents({})
            
            result_data['overview'] = {
                'total_products': total_products,
                'total_orders': total_orders,
                'total_customers': total_customers,
                'total_reviews': total_reviews
            }
        
        return result_data

class WebSearchAgent:
    """Agent for web searches to enrich product information"""
    
    async def search(self, query: str) -> str:
        # Simulated web search functionality
        # In production, integrate with actual search API
        return f"Web search results for '{query}': [Simulated] Latest trends and information about {query}."

class UtilityAgent:
    """Agent for utility functions like translation, definitions, etc."""
    
    async def translate(self, text: str, target_lang: str) -> str:
        return f"[Translation to {target_lang}]: {text}"
    
    async def define(self, term: str) -> str:
        definitions = {
            'e-commerce': 'Electronic commerce - buying and selling of goods online',
            'freight': 'Transportation cost for shipping goods',
            'order status': 'Current state of an order (processing, shipped, delivered, etc.)'
        }
        return definitions.get(term.lower(), f"Definition of {term}: [Look up required]")

class AgentOrchestrator:
    """Main orchestrator that routes requests to appropriate agents"""
    
    def __init__(self, db):
        self.data_agent = DataAgent(db)
        self.web_agent = WebSearchAgent()
        self.utility_agent = UtilityAgent()
    
    async def process_message(self, session_id: str, message: str) -> Dict[str, Any]:
        # Initialize LLM chat
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message="""You are an intelligent e-commerce data analyst assistant. 
            You help users understand their e-commerce operations data through natural conversations.
            
            You have access to:
            - E-commerce database (products, orders, customers, reviews, order items)
            - Web search for additional product information
            - Utility functions (translations, definitions, location lookups)
            
            Be conversational, helpful, and provide actionable insights.
            When presenting data, format it clearly and highlight key findings."""
        ).with_model("openai", "gpt-4o")
        
        # Determine intent and route to appropriate agent
        message_lower = message.lower()
        
        # Check for utility requests
        if 'translate' in message_lower:
            result = await self.utility_agent.translate(message, 'pt-BR')
            user_msg = UserMessage(text=f"User asked for translation. Result: {result}")
            response = await chat.send_message(user_msg)
            return {'response': response, 'type': 'utility'}
        
        if 'define' in message_lower or 'what is' in message_lower or 'meaning of' in message_lower:
            for term in ['e-commerce', 'freight', 'order status']:
                if term in message_lower:
                    result = await self.utility_agent.define(term)
                    user_msg = UserMessage(text=f"User asked for definition. Result: {result}")
                    response = await chat.send_message(user_msg)
                    return {'response': response, 'type': 'utility'}
        
        # Check for web search requests
        if 'search' in message_lower or 'look up' in message_lower or 'find information about' in message_lower:
            search_result = await self.web_agent.search(message)
            user_msg = UserMessage(text=f"User requested web search. Here's what was found: {search_result}. Provide a helpful summary.")
            response = await chat.send_message(user_msg)
            return {'response': response, 'type': 'web_search'}
        
        # Default: Query the data
        data_result = await self.data_agent.execute_query(message, chat)
        
        # Create comprehensive prompt for LLM with data
        data_summary = json.dumps(data_result, indent=2, default=str)
        user_msg = UserMessage(
            text=f"""User question: {message}

Relevant data from the database:
{data_summary}

Please provide a clear, conversational answer to the user's question based on this data.
Highlight key insights and statistics. Be specific with numbers."""
        )
        
        response = await chat.send_message(user_msg)
        
        return {
            'response': response,
            'data': data_result,
            'type': 'data_query'
        }

# Initialize orchestrator
orchestrator = AgentOrchestrator(db)

# API Routes
@api_router.get("/")
async def root():
    return {"message": "E-commerce Insights API", "status": "active"}

@api_router.post("/sessions", response_model=SessionResponse)
async def create_session(session_data: SessionCreate):
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    session = {
        'session_id': session_id,
        'session_name': session_data.session_name,
        'created_at': datetime.now(timezone.utc).isoformat(),
        'message_count': 0
    }
    await db.sessions.insert_one(session)
    return session

@api_router.get("/sessions", response_model=List[SessionResponse])
async def get_sessions():
    """Get all chat sessions"""
    sessions = await db.sessions.find({}, {'_id': 0}).sort('created_at', -1).to_list(100)
    return sessions

@api_router.post("/chat", response_model=ChatResponse)
async def chat(chat_msg: ChatMessage):
    """Process chat message and return response"""
    try:
        # Process message through orchestrator
        result = await orchestrator.process_message(chat_msg.session_id, chat_msg.message)
        
        # Save to chat history
        history_entry = {
            'session_id': chat_msg.session_id,
            'user_message': chat_msg.message,
            'assistant_response': result['response'],
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'data': result.get('data'),
            'type': result.get('type')
        }
        await db.chat_history.insert_one(history_entry)
        
        # Update session message count
        await db.sessions.update_one(
            {'session_id': chat_msg.session_id},
            {'$inc': {'message_count': 1}}
        )
        
        return ChatResponse(
            response=result['response'],
            data=result.get('data'),
            visualization=result.get('visualization')
        )
    except Exception as e:
        logging.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    history = await db.chat_history.find(
        {'session_id': session_id},
        {'_id': 0}
    ).sort('timestamp', 1).to_list(1000)
    return history

@api_router.get("/data/stats")
async def get_data_stats():
    """Get overall data statistics"""
    stats = {
        'total_products': await db.products.count_documents({}),
        'total_orders': await db.orders.count_documents({}),
        'total_customers': await db.customers.count_documents({}),
        'total_reviews': await db.reviews.count_documents({}),
        'total_order_items': await db.order_items.count_documents({})
    }
    
    # Category breakdown
    category_pipeline = [
        {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}}
    ]
    categories = await db.products.aggregate(category_pipeline).to_list(100)
    stats['categories'] = categories
    
    # Order status breakdown
    status_pipeline = [
        {'$group': {'_id': '$order_status', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}}
    ]
    order_status = await db.orders.aggregate(status_pipeline).to_list(100)
    stats['order_status'] = order_status
    
    return stats

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
