"""Index database schema into vector store."""

from app.database.connection import get_schema_info
from app.rag.vectorstore import schema_store


def index_schema():
    """Index the current database schema into FAISS."""
    print("📊 Fetching database schema...")
    schema_info = get_schema_info()
    
    print("🔧 Building vector index...")
    schema_store.build_index(schema_info)
    
    print("✅ Schema indexed successfully!")
    return schema_info


if __name__ == "__main__":
    index_schema()
