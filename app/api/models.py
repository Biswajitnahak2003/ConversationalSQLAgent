"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    """Request model for natural language query."""
    question: str = Field(..., description="Natural language question about the database")
    chat_history: Optional[list[dict]] = Field(default=None, description="Previous conversation history")


class QueryResponse(BaseModel):
    """Response model for query result."""
    question: str = Field(..., description="Original question")
    sql_query: str = Field(..., description="Generated SQL query")
    response: str = Field(..., description="Natural language response")
    execution_result: dict = Field(default={}, description="Raw query results")
    status: str = Field(..., description="Query status (success/error)")


class SchemaResponse(BaseModel):
    """Response model for schema information."""
    schema_info: str = Field(..., description="Database schema information")
    tables: list[str] = Field(..., description="List of table names")


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(default="healthy")
    database: str = Field(default="connected")
