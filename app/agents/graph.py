"""LangGraph workflow for SQL agent."""

from langgraph.graph import StateGraph, END

from app.agents.state import AgentState
from app.agents.schema_retriever import retrieve_schema
from app.agents.sql_generator import generate_sql
from app.agents.validator import validate_sql
from app.agents.executor import execute_sql
from app.agents.formatter import format_response


def should_execute(state: AgentState) -> str:
    """Decide whether to execute or return error."""
    if state.get("is_valid", False):
        return "execute"
    return "format_error"


def build_graph() -> StateGraph:
    """Build the SQL agent workflow graph."""
    
    # Create graph with state
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("retrieve_schema", retrieve_schema)
    workflow.add_node("generate_sql", generate_sql)
    workflow.add_node("validate_sql", validate_sql)
    workflow.add_node("execute_sql", execute_sql)
    workflow.add_node("format_response", format_response)
    
    # Add edges
    workflow.set_entry_point("retrieve_schema")
    workflow.add_edge("retrieve_schema", "generate_sql")
    workflow.add_edge("generate_sql", "validate_sql")
    
    # Conditional edge based on validation
    workflow.add_conditional_edges(
        "validate_sql",
        should_execute,
        {
            "execute": "execute_sql",
            "format_error": "format_response"
        }
    )
    
    workflow.add_edge("execute_sql", "format_response")
    workflow.add_edge("format_response", END)
    
    return workflow.compile()


# Compiled graph instance
sql_agent = build_graph()


async def run_query(question: str, chat_history: list = None) -> dict:
    """
    Run a natural language query through the SQL agent.
    
    Args:
        question: Natural language question
        chat_history: Previous conversation for context
        
    Returns:
        dict with response, sql_query, and execution_result
    """
    initial_state = {
        "question": question,
        "chat_history": chat_history or [],
        "schema_context": "",
        "sql_query": "",
        "is_valid": False,
        "validation_error": "",
        "execution_result": {},
        "execution_error": "",
        "response": "",
        "status": "",
        "error_message": ""
    }
    
    # Run the graph
    final_state = sql_agent.invoke(initial_state)
    
    return {
        "question": question,
        "sql_query": final_state.get("sql_query", ""),
        "response": final_state.get("response", ""),
        "execution_result": final_state.get("execution_result", {}),
        "status": final_state.get("status", "unknown")
    }
