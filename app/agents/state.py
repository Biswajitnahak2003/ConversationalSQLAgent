"""Agent state definition for LangGraph workflow."""

from typing import TypedDict, Annotated, Literal
from operator import add


class AgentState(TypedDict):
    """State for the SQL agent workflow."""
    
    # User input
    question: str
    
    # Conversation history for follow-up questions
    chat_history: list[dict]
    
    # Retrieved schema context
    schema_context: str
    
    # Generated SQL query
    sql_query: str
    
    # Validation result
    is_valid: bool
    validation_error: str
    
    # Execution result
    execution_result: dict
    execution_error: str
    
    # Final formatted response
    response: str
    
    # Workflow status
    status: Literal["success", "error", "needs_retry"]
    error_message: str
