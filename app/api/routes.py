"""API routes for the SQL agent."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from app.api.models import QueryRequest, QueryResponse, SchemaResponse, HealthResponse
from app.agents.graph import run_query
from app.database.connection import get_engine, get_schema_info

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_database(request: QueryRequest) -> QueryResponse:
    """
    Convert natural language question to SQL and execute.
    
    Args:
        request: QueryRequest with question and optional chat history
        
    Returns:
        QueryResponse with SQL, results, and natural language response
    """
    try:
        result = await run_query(
            question=request.question,
            chat_history=request.chat_history
        )
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema", response_model=SchemaResponse)
async def get_schema() -> SchemaResponse:
    """
    Get database schema information.
    
    Returns:
        SchemaResponse with schema details and table list
    """
    try:
        schema_info = get_schema_info()
        
        # Extract table names
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ))
            tables = [row[0] for row in result]
        
        return SchemaResponse(schema_info=schema_info, tables=tables)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.
    
    Returns:
        HealthResponse with status
    """
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return HealthResponse(status="healthy", database="connected")
    except Exception as e:
        return HealthResponse(status="unhealthy", database=str(e))
