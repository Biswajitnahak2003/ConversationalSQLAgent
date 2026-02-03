# Conversational SQL Agent

A natural language interface to databases powered by LangGraph, Google Gemini, and FAISS.

##  Features

- **Natural Language Queries**: Ask questions in plain English
- **SQL Generation**: Automatically generates correct SQL
- **Schema RAG**: Understands your database structure
- **Safe Execution**: Read-only queries with validation
- **Conversation Memory**: Follow-up questions work
- **UI**: Streamlit chat interface

##  Architecture

```
User Query → Schema RAG → SQL Generator → Validator → Executor → Formatter → Response
```

##  Tech Stack

- **LangGraph**: Multi-agent orchestration
- **Google Gemini**: LLM for SQL generation
- **FAISS**: Vector store for schema RAG
- **FastAPI**: Backend API
- **Streamlit**: Frontend UI
- **SQLite**: Demo database
- **Docker**: Containerized deployment

##  Setup

### Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- Google Gemini API key

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/sql-agent.git
cd sql-agent

# Create virtual environment and install dependencies
uv venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

uv pip install -r requirements.txt

# Set up environment variables
copy .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### Initialize Database

```bash
python -m app.database.seed_data
python -m app.rag.schema_indexer
```

### Run the Application

```bash
# Start FastAPI backend
uvicorn app.main:app --reload --port 8000

# In a new terminal, start Streamlit frontend
streamlit run frontend/streamlit_app.py
```

### Docker (Alternative)

```bash
docker-compose up --build
```

##  Environment Variables

| Variable | Description |
|----------|-------------|
| `GOOGLE_API_KEY` | Your Google Gemini API key |
| `DATABASE_URL` | SQLite database path (default: `data/ecommerce.db`) |

##  Sample Queries

Try these queries in the UI:

| Query | What it does |
|-------|--------------|
| "Show all customers" | Lists all customers |
| "Top 5 products by revenue" | Sales analytics |
| "How many orders this month?" | Order count with date filter |
| "Average order value" | Calculates AOV |
| "Customers who spent more than $500" | High-value customer filter |

##  Testing

```bash
uv pip install pytest
python -m pytest tests/ -v
```

##  API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/query` | Send natural language query |
| GET | `/schema` | Get database schema |
| GET | `/health` | Health check |

##  License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
