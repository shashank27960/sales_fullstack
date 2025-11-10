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
app = FastAPI(title="E-commerce Insights AI", version="1.0.0")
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
    session_name: Optional[str] = "New Analysis Session"

class SessionResponse(BaseModel):
    session_id: str
    session_name: str
    created_at: str
    message_count: int

# Enhanced Agent System
class DataAgent:
    """Enhanced agent for querying e-commerce data with advanced analytics"""
    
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
        """Execute data query based on intent with enhanced analytics"""
        schema = await self.get_schema_info()
        
        # Query the data based on intent keywords
        result_data = {}
        query_lower = query_intent.lower()
        
        # Product analysis
        if any(word in query_lower for word in ['product', 'category', 'categories', 'item']):
            # Get category statistics
            pipeline = [
                {'$group': {
                    '_id': '$category', 
                    'count': {'$sum': 1}, 
                    'avg_price': {'$avg': '$price'},
                    'total_value': {'$sum': '$price'}
                }},
                {'$sort': {'count': -1}}
            ]
            categories = await self.db.products.aggregate(pipeline).to_list(100)
            result_data['category_stats'] = categories
            
            # Get price ranges
            price_pipeline = [
                {'$group': {
                    '_id': None,
                    'min_price': {'$min': '$price'},
                    'max_price': {'$max': '$price'},
                    'avg_price': {'$avg': '$price'}
                }}
            ]
            price_stats = await self.db.products.aggregate(price_pipeline).to_list(1)
            if price_stats:
                result_data['price_stats'] = price_stats[0]
        
        # Order analysis
        if any(word in query_lower for word in ['order', 'orders', 'sales', 'purchase', 'delivery']):
            # Order statistics
            pipeline = [
                {'$group': {'_id': '$order_status', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}}
            ]
            order_stats = await self.db.orders.aggregate(pipeline).to_list(100)
            result_data['order_stats'] = order_stats
            
            # Calculate delivery success rate
            total_orders = await self.db.orders.count_documents({})
            delivered_orders = await self.db.orders.count_documents({'order_status': 'delivered'})
            if total_orders > 0:
                result_data['delivery_metrics'] = {
                    'total_orders': total_orders,
                    'delivered_orders': delivered_orders,
                    'delivery_rate': round((delivered_orders / total_orders) * 100, 2)
                }
            
            # Average order value
            aov_pipeline = [
                {'$lookup': {
                    'from': 'order_items',
                    'localField': 'order_id',
                    'foreignField': 'order_id',
                    'as': 'items'
                }},
                {'$unwind': '$items'},
                {'$group': {
                    '_id': '$order_id',
                    'order_value': {'$sum': '$items.price'}
                }},
                {'$group': {
                    '_id': None,
                    'avg_order_value': {'$avg': '$order_value'},
                    'total_revenue': {'$sum': '$order_value'}
                }}
            ]
            aov_result = await self.db.orders.aggregate(aov_pipeline).to_list(1)
            if aov_result:
                result_data['order_value_stats'] = aov_result[0]
        
        # Review analysis
        if any(word in query_lower for word in ['review', 'rating', 'feedback', 'satisfaction']):
            # Rating statistics
            pipeline = [
                {'$group': {'_id': '$review_score', 'count': {'$sum': 1}}},
                {'$sort': {'_id': -1}}
            ]
            rating_stats = await self.db.reviews.aggregate(pipeline).to_list(100)
            result_data['rating_stats'] = rating_stats
            
            # Calculate average rating
            avg_pipeline = [
                {'$group': {
                    '_id': None,
                    'avg_rating': {'$avg': '$review_score'},
                    'total_reviews': {'$sum': 1}
                }}
            ]
            avg_result = await self.db.reviews.aggregate(avg_pipeline).to_list(1)
            if avg_result:
                result_data['review_metrics'] = avg_result[0]
        
        # Customer analysis
        if any(word in query_lower for word in ['customer', 'customers', 'location', 'city', 'state']):
            # Top cities
            pipeline = [
                {'$group': {'_id': '$customer_city', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}},
                {'$limit': 10}
            ]
            city_stats = await self.db.customers.aggregate(pipeline).to_list(100)
            result_data['top_cities'] = city_stats
            
            # State distribution
            state_pipeline = [
                {'$group': {'_id': '$customer_state', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}}
            ]
            state_stats = await self.db.customers.aggregate(state_pipeline).to_list(100)
            result_data['state_distribution'] = state_stats
        
        # Overview query
        if any(word in query_lower for word in ['overview', 'summary', 'total', 'overall', 'dashboard']):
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
        
        # If no specific data was found, provide overview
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
        return f"External knowledge: Based on market trends, {query} shows growing consumer interest with positive market outlook."

class UtilityAgent:
    """Enhanced utility agent for translations, definitions, and more"""
    
    async def translate(self, text: str, target_lang: str) -> str:
        return f"[Translation to {target_lang}]: {text}"
    
    async def define(self, term: str) -> str:
        definitions = {
            'e-commerce': 'Electronic commerce - buying and selling of goods and services online through digital platforms',
            'freight': 'The cost associated with transporting goods from seller to buyer',
            'order status': 'Current state of an order in its lifecycle (processing, shipped, delivered, canceled)',
            'conversion rate': 'Percentage of visitors who complete a desired action (purchase)',
            'average order value': 'The average amount spent per order (total revenue ÷ number of orders)',
            'churn rate': 'Percentage of customers who stop doing business over a period'
        }
        return definitions.get(term.lower(), f"Definition: {term} is a term used in e-commerce operations")

class AgentOrchestrator:
    """Enhanced orchestrator with improved routing and error handling"""
    
    def __init__(self, db):
        self.data_agent = DataAgent(db)
        self.web_agent = WebSearchAgent()
        self.utility_agent = UtilityAgent()
    
    async def process_message(self, session_id: str, message: str) -> Dict[str, Any]:
        try:
            # Initialize LLM chat
            chat = LlmChat(
                api_key=EMERGENT_LLM_KEY,
                session_id=session_id,
                system_message="""You are an expert e-commerce data analyst AI assistant. 
                You help users understand their business data through natural, insightful conversations.
                
                Your capabilities:
                - Analyze sales, products, orders, customers, and reviews data
                - Provide statistical insights and trends
                - Answer questions with specific numbers and metrics
                - Explain business implications of data patterns
                - Offer actionable recommendations
                
                Be conversational, precise, and focus on delivering value through data-driven insights.
                When presenting statistics, always highlight the key takeaways and business impact."""
            ).with_model("openai", "gpt-4o")
            
            message_lower = message.lower()
            
            # Check for utility requests
            if 'translate' in message_lower:
                result = await self.utility_agent.translate(message, 'pt-BR')
                user_msg = UserMessage(text=f"User requested translation. Result: {result}")
                response = await chat.send_message(user_msg)
                return {'response': response, 'type': 'utility'}
            
            if any(keyword in message_lower for keyword in ['define', 'what is', 'what does', 'meaning of', 'explain']):
                for term in ['e-commerce', 'freight', 'order status', 'conversion rate', 'average order value', 'churn rate']:
                    if term in message_lower:
                        result = await self.utility_agent.define(term)
                        user_msg = UserMessage(text=f"User asked for definition. {result}. Provide a clear explanation.")
                        response = await chat.send_message(user_msg)
                        return {'response': response, 'type': 'utility'}
            
            # Check for web search requests
            if any(keyword in message_lower for keyword in ['search', 'look up', 'find information', 'research']):
                search_result = await self.web_agent.search(message)
                user_msg = UserMessage(text=f"User requested information: {search_result}. Provide helpful insights.")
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

Provide a clear, insightful answer based on this data. Include:
1. Direct answer to the question with specific numbers
2. Key insights and patterns
3. Business implications
4. Any notable observations

Be conversational but precise."""
            )
            
            response = await chat.send_message(user_msg)
            
            return {
                'response': response,
                'data': data_result,
                'type': 'data_query'
            }
        except Exception as e:
            logging.error(f"Error in orchestrator: {str(e)}")
            return {
                'response': 'I encountered an error processing your request. Please try rephrasing your question or try again.',
                'type': 'error',
                'error': str(e)
            }

# Initialize orchestrator
orchestrator = AgentOrchestrator(db)

# API Routes
@api_router.get("/")
async def root():
    return {
        "message": "E-commerce Insights API", 
        "status": "active",
        "version": "1.0.0"
    }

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
        raise HTTPException(status_code=500, detail="An error occurred processing your message")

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
