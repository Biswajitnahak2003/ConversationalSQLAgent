"""SQL validator agent - validates SQL for safety and correctness."""

import re
from app.agents.state import AgentState


# Dangerous SQL patterns to block
DANGEROUS_PATTERNS = [
    r"\bDROP\b",
    r"\bDELETE\b",
    r"\bTRUNCATE\b",
    r"\bINSERT\b",
    r"\bUPDATE\b",
    r"\bALTER\b",
    r"\bCREATE\b",
    r"\bGRANT\b",
    r"\bREVOKE\b",
    r"\bEXEC\b",
    r"\bEXECUTE\b",
    r"--",  # SQL comments (potential injection)
    r"/\*",  # Block comments
    r"\bUNION\b.*\bSELECT\b",  # UNION injection
]


def validate_sql(state: AgentState) -> dict:
    """
    Validate the generated SQL query for safety and correctness.
    
    Checks:
    1. Only SELECT queries allowed
    2. No dangerous keywords
    3. Basic syntax validation
    """
    sql = state.get("sql_query", "")
    
    if not sql:
        return {
            "is_valid": False,
            "validation_error": "No SQL query generated"
        }
    
    sql_upper = sql.upper().strip()
    
    # Check if it starts with SELECT
    if not sql_upper.startswith("SELECT"):
        return {
            "is_valid": False,
            "validation_error": "Only SELECT queries are allowed"
        }
    
    # Check for dangerous patterns
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, sql_upper, re.IGNORECASE):
            return {
                "is_valid": False,
                "validation_error": f"Query contains forbidden pattern: {pattern}"
            }
    
    # Check for balanced parentheses
    if sql.count("(") != sql.count(")"):
        return {
            "is_valid": False,
            "validation_error": "Unbalanced parentheses in query"
        }
    
    # Check for basic SELECT structure
    if "FROM" not in sql_upper:
        return {
            "is_valid": False,
            "validation_error": "Query missing FROM clause"
        }
    
    return {
        "is_valid": True,
        "validation_error": ""
    }
