# E-commerce Insights AI - Maersk Campus Hiring Assignment

A GenAI-based agentic system that enables natural language interaction with e-commerce data, powered by GPT-4o and featuring intelligent data analysis, conversational memory, and rich visualizations.

## 🎯 Overview

This application demonstrates an advanced agentic AI system that allows users to chat with their e-commerce data using natural language. The system intelligently routes queries to specialized agents, maintains conversational context, and provides actionable insights through interactive visualizations.

## ✨ Key Features

### Core Functionality
- **Natural Language Queries**: Ask questions in plain English about sales, products, customers, and reviews
- **Multi-Agent Architecture**: Specialized agents for data analysis, web search, and utility functions
- **Conversational Memory**: Maintains context across multiple turns for coherent dialogues
- **Rich Visualizations**: Interactive charts and graphs using Recharts (bar charts, pie charts)
- **Session Management**: Multiple chat sessions with persistent history

### Intelligence & Capabilities
1. **Data Analysis Agent**
   - Complex aggregations and filtering on MongoDB collections
   - Statistical insights (averages, counts, distributions)
   - Category analysis and trending
   - Customer demographics and location analysis

2. **Web Search Agent** (Simulated)
   - External knowledge integration for product information
   - Extensible for real API integration

3. **Utility Agent**
   - Translations
   - Definitions
   - Location lookups
   - Extensible for additional utilities

### User Experience
- Modern, polished UI with gradient backgrounds and glass-morphism effects
- Responsive design for all screen sizes
- Real-time loading indicators
- Example questions for quick start
- Session switching and management
- Statistics dashboard

## 🏗️ Architecture

### Tech Stack
- **Frontend**: React 19, Tailwind CSS, Shadcn/UI, Recharts
- **Backend**: FastAPI (Python), Motor (async MongoDB driver)
- **Database**: MongoDB
- **AI/ML**: GPT-4o via Emergent Universal LLM Key
- **Integration Library**: emergentintegrations (custom LLM wrapper)

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (React)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Chat UI      │  │ Visualizations│  │ Sessions     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                             ↕
┌─────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                     │
│  ┌───────────────────────────────────────────────────────┐  │
│  │            Agent Orchestrator                         │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐      │  │
│  │  │ Data Agent │  │ Web Search │  │ Utility    │      │  │
│  │  │            │  │ Agent      │  │ Agent      │      │  │
│  │  └────────────┘  └────────────┘  └────────────┘      │  │
│  └───────────────────────────────────────────────────────┘  │
│                             ↕                                 │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              LLM Chat (emergentintegrations)          │  │
│  │                    GPT-4o Integration                  │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                             ↕
┌─────────────────────────────────────────────────────────────┐
│                     MongoDB Database                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Products │  │ Orders   │  │ Customers│  │ Reviews  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│  ┌──────────┐  ┌──────────┐                                │
│  │ Sessions │  │ Chat     │                                │
│  │          │  │ History  │                                │
│  └──────────┘  └──────────┘                                │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Setup & Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB
- Yarn package manager

### Installation Steps

1. **Clone the repository**
```bash
git clone <repository-url>
cd /app
```

2. **Backend Setup**
```bash
# Install Python dependencies
pip install -r backend/requirements.txt

# Generate sample data
python scripts/generate_data.py

# Load data into MongoDB
python scripts/load_to_mongo.py
```

3. **Frontend Setup**
```bash
cd frontend
yarn install
```

4. **Start the Application**
```bash
# Backend (from /app)
cd backend
uvicorn server:app --host 0.0.0.0 --port 8001

# Frontend (from /app/frontend)
yarn start
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

## 💡 Usage Examples

### Example Queries

1. **Category Analysis**
   - "What are the top selling product categories?"
   - "Which category has the highest average price?"

2. **Order Insights**
   - "How many orders were delivered successfully?"
   - "What's the distribution of order statuses?"

3. **Customer Analytics**
   - "Which cities have the most customers?"
   - "What's the customer distribution across states?"

4. **Review Analysis**
   - "What is the average review rating?"
   - "Show me the rating distribution"

5. **Utility Functions**
   - "Translate 'Hello' to Portuguese"
   - "Define e-commerce"

## 📈 Future Enhancements

If I had more time, I would add:

1. **Advanced Analytics**
   - Time-series analysis (sales trends over time)
   - Predictive analytics (forecasting)
   - Anomaly detection
   - Cohort analysis

2. **Enhanced Agent Capabilities**
   - Real web search integration (Perplexity API, Tavily)
   - SQL query generation for complex joins
   - Multi-step reasoning for complex queries
   - Tool use (calculator, data export)

3. **Data Visualization**
   - More chart types (line, area, scatter, heatmaps)
   - Interactive filters and drill-downs
   - Export to PDF/Excel
   - Custom dashboard builder

4. **User Features**
   - User authentication and authorization
   - Saved queries and reports
   - Email alerts and notifications
   - Collaborative sessions

5. **Performance Optimization**
   - Query result caching
   - Database indexing strategies
   - Lazy loading and pagination
   - Response streaming

## 🎨 Design Philosophy

### UI/UX Principles
- **Modern Aesthetics**: Gradient backgrounds, soft shadows, glass-morphism effects
- **User-Centric**: Example questions, loading indicators, clear feedback
- **Responsive**: Works seamlessly on desktop, tablet, and mobile

### Color Palette
- Primary: Blue to Indigo gradients
- Accent colors: Emerald, Purple, Amber for different data categories
- Background: Light gray gradients for subtle depth

### Typography
- Headings: Space Grotesk (bold, modern)
- Body: Figtree (clean, readable)

## 📄 License

This project was created as part of the Maersk AI/ML Internship Campus Hiring Assignment.

---

**Note**: This application uses the Emergent Universal LLM Key which provides access to GPT-4o without requiring individual API keys.
