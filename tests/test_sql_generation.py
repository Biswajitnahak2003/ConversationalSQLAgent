"""Tests for SQL generation accuracy."""

import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestSQLGeneration:
    """Test SQL generation from natural language."""
    
    def test_simple_select(self):
        """Test simple SELECT query generation."""
        # This would require actual API call or mocking
        # For now, we test the validation logic
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "SELECT * FROM customers;"}
        result = validate_sql(state)
        assert result["is_valid"] is True
    
    def test_blocks_drop_query(self):
        """Test that DROP queries are blocked."""
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "DROP TABLE customers;"}
        result = validate_sql(state)
        assert result["is_valid"] is False
    
    def test_blocks_delete_query(self):
        """Test that DELETE queries are blocked."""
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "DELETE FROM customers WHERE id = 1;"}
        result = validate_sql(state)
        assert result["is_valid"] is False
    
    def test_blocks_insert_query(self):
        """Test that INSERT queries are blocked."""
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "INSERT INTO customers (name) VALUES ('test');"}
        result = validate_sql(state)
        assert result["is_valid"] is False
    
    def test_blocks_update_query(self):
        """Test that UPDATE queries are blocked."""
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "UPDATE customers SET name = 'test' WHERE id = 1;"}
        result = validate_sql(state)
        assert result["is_valid"] is False
    
    def test_allows_complex_select(self):
        """Test that complex SELECT with JOINs is allowed."""
        from app.agents.validator import validate_sql
        
        state = {
            "sql_query": """
                SELECT c.first_name, c.last_name, SUM(o.total_amount) as total
                FROM customers c
                JOIN orders o ON c.id = o.customer_id
                GROUP BY c.id
                ORDER BY total DESC
                LIMIT 10;
            """
        }
        result = validate_sql(state)
        assert result["is_valid"] is True
    
    def test_detects_unbalanced_parentheses(self):
        """Test that unbalanced parentheses are detected."""
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "SELECT COUNT(* FROM customers;"}
        result = validate_sql(state)
        assert result["is_valid"] is False
    
    def test_requires_from_clause(self):
        """Test that FROM clause is required."""
        from app.agents.validator import validate_sql
        
        state = {"sql_query": "SELECT 1 + 1;"}
        result = validate_sql(state)
        assert result["is_valid"] is False


class TestDatabaseConnection:
    """Test database connection and query execution."""
    
    def test_query_execution(self):
        """Test that queries can be executed."""
        from app.database.seed_data import seed_database
        from app.database.connection import execute_query
        
        # Seed database first
        seed_database()
        
        # Execute a simple query
        result = execute_query("SELECT COUNT(*) as count FROM customers;")
        
        assert "columns" in result
        assert "rows" in result
        assert result["row_count"] >= 1
    
    def test_blocks_write_operations(self):
        """Test that write operations are blocked."""
        from app.database.connection import execute_query
        
        with pytest.raises(ValueError):
            execute_query("DELETE FROM customers;", read_only=True)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
