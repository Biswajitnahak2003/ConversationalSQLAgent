"""Response formatter agent - formats results for human consumption."""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.config import settings
from app.agents.state import AgentState


FORMATTER_PROMPT = """You are a helpful data analyst assistant. Format the SQL query results into a clear, human-readable response.

## User Question
{question}

## SQL Query Used
{sql_query}

## Query Results
Columns: {columns}
Number of rows: {row_count}
Data (first 20 rows):
{rows}

## Instructions
1. Provide a natural language summary of the results
2. Highlight key insights or numbers
3. If there's an error, explain it clearly
4. Keep the response concise but informative
5. Use markdown formatting for clarity (tables, bold, etc.)

Format the response:"""


def get_llm():
    """Get LLM instance."""
    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        google_api_key=settings.google_api_key,
        temperature=0.3
    )


def format_response(state: AgentState) -> dict:
    """
    Format the query results into a human-readable response.
    
    Uses LLM to generate natural language summary.
    """
    # Handle error cases
    if state.get("status") == "error":
        error = state.get("execution_error") or state.get("validation_error") or "Unknown error"
        return {
            "response": f"❌ **Error**: {error}\n\nPlease try rephrasing your question."
        }
    
    result = state.get("execution_result", {})
    
    if not result:
        return {
            "response": "No results found for your query."
        }
    
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(FORMATTER_PROMPT)
    
    # Format rows for display (limit to 20)
    rows = result.get("rows", [])[:20]
    rows_str = "\n".join([str(row) for row in rows])
    
    messages = prompt.format_messages(
        question=state["question"],
        sql_query=state.get("sql_query", "N/A"),
        columns=result.get("columns", []),
        row_count=result.get("row_count", 0),
        rows=rows_str or "No data"
    )
    
    response = llm.invoke(messages)
    
    return {"response": response.content}
