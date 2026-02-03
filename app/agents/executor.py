"""SQL executor agent - safely executes SQL queries."""

from app.database.connection import execute_query
from app.agents.state import AgentState


def execute_sql(state: AgentState) -> dict:
    """
    Execute the validated SQL query against the database.
    
    Only executes if validation passed.
    """
    if not state.get("is_valid", False):
        return {
            "execution_result": {},
            "execution_error": state.get("validation_error", "Validation failed"),
            "status": "error"
        }
    
    sql = state.get("sql_query", "")
    
    try:
        result = execute_query(sql, read_only=True)
        return {
            "execution_result": result,
            "execution_error": "",
            "status": "success"
        }
    except Exception as e:
        return {
            "execution_result": {},
            "execution_error": str(e),
            "status": "error"
        }
