"""SQL generator agent - converts natural language to SQL."""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.config import settings
from app.agents.state import AgentState


SQL_GENERATION_PROMPT = """You are an expert SQL query generator. Your task is to convert natural language questions into valid SQLite SQL queries.

## Database Schema
{schema_context}

## Important Rules
1. ONLY generate SELECT queries - no INSERT, UPDATE, DELETE, DROP, etc.
2. Use proper table aliases for clarity
3. Always use proper JOIN syntax when combining tables
4. For dates, use SQLite date functions like date('now', '-30 days')
5. Use LIMIT for queries that might return many rows (default: LIMIT 100)
6. Return ONLY the SQL query, no explanations

## Conversation History
{chat_history}

## Current Question
{question}

Generate the SQL query:"""


def get_llm():
    """Get LLM instance."""
    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        google_api_key=settings.google_api_key,
        temperature=0
    )


def generate_sql(state: AgentState) -> dict:
    """
    Generate SQL query from natural language question.
    
    Uses the retrieved schema context and conversation history.
    """
    llm = get_llm()
    
    prompt = ChatPromptTemplate.from_template(SQL_GENERATION_PROMPT)
    
    # Format chat history
    history_str = ""
    if state.get("chat_history"):
        history_str = "\n".join([
            f"User: {msg['question']}\nSQL: {msg.get('sql', 'N/A')}"
            for msg in state["chat_history"][-3:]  # Last 3 exchanges
        ])
    
    messages = prompt.format_messages(
        schema_context=state.get("schema_context", "No schema available"),
        chat_history=history_str or "No previous conversation",
        question=state["question"]
    )
    
    response = llm.invoke(messages)
    sql_query = response.content.strip()
    
    # Clean up the SQL (remove markdown code blocks if present)
    if sql_query.startswith("```"):
        lines = sql_query.split("\n")
        sql_query = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
    
    sql_query = sql_query.strip().rstrip(";") + ";"
    
    return {"sql_query": sql_query}
