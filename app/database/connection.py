"""Database connection handler."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from pathlib import Path

from app.config import settings


def get_database_path() -> Path:
    """Get absolute path to database file."""
    db_path = settings.base_dir / settings.database_url
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return db_path


def get_engine():
    """Create database engine."""
    db_path = get_database_path()
    return create_engine(f"sqlite:///{db_path}", echo=False)


def get_session():
    """Get database session."""
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def execute_query(query: str, read_only: bool = True) -> dict:
    """
    Execute SQL query and return results.
    
    Args:
        query: SQL query string
        read_only: If True, only allow SELECT queries
        
    Returns:
        dict with columns and rows
    """
    if read_only:
        # Basic validation - only allow SELECT
        query_lower = query.strip().lower()
        if not query_lower.startswith("select"):
            raise ValueError("Only SELECT queries are allowed in read-only mode")
        
        # Block dangerous keywords
        dangerous = ["drop", "delete", "insert", "update", "alter", "create", "truncate"]
        for keyword in dangerous:
            if keyword in query_lower:
                raise ValueError(f"Query contains forbidden keyword: {keyword}")
    
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text(query))
        columns = list(result.keys())
        rows = [list(row) for row in result.fetchall()]
        
    return {
        "columns": columns,
        "rows": rows,
        "row_count": len(rows)
    }


def get_schema_info() -> str:
    """Get database schema as formatted string."""
    engine = get_engine()
    schema_info = []
    
    with engine.connect() as conn:
        # Get all tables
        tables_result = conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ))
        tables = [row[0] for row in tables_result]
        
        for table in tables:
            # Get table info
            columns_result = conn.execute(text(f"PRAGMA table_info({table})"))
            columns = columns_result.fetchall()
            
            table_info = f"Table: {table}\n"
            table_info += "Columns:\n"
            for col in columns:
                col_name = col[1]
                col_type = col[2]
                is_pk = col[5]
                nullable = "NOT NULL" if col[3] else "NULL"
                pk_str = " (PRIMARY KEY)" if is_pk else ""
                table_info += f"  - {col_name}: {col_type} {nullable}{pk_str}\n"
            
            # Get sample data
            sample_result = conn.execute(text(f"SELECT * FROM {table} LIMIT 3"))
            sample_rows = sample_result.fetchall()
            if sample_rows:
                table_info += "Sample data:\n"
                for row in sample_rows:
                    table_info += f"  {row}\n"
            
            schema_info.append(table_info)
    
    return "\n".join(schema_info)
