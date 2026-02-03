"""FAISS vector store for schema RAG."""

from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from app.rag.embeddings import get_embeddings
from app.config import settings


class SchemaVectorStore:
    """Vector store for database schema."""
    
    def __init__(self):
        self.embeddings = get_embeddings()
        self.vectorstore = None
        self.store_path = settings.data_dir / "schema_index"
    
    def create_schema_documents(self, schema_info: str) -> list[Document]:
        """Create documents from schema information."""
        
        # Split schema into chunks per table
        tables = schema_info.split("\n\n")
        documents = []
        
        for table in tables:
            if table.strip():
                # Extract table name for metadata
                lines = table.strip().split("\n")
                table_name = ""
                if lines and lines[0].startswith("Table:"):
                    table_name = lines[0].replace("Table:", "").strip()
                
                doc = Document(
                    page_content=table,
                    metadata={"table_name": table_name}
                )
                documents.append(doc)
        
        return documents
    
    def build_index(self, schema_info: str):
        """Build FAISS index from schema information."""
        documents = self.create_schema_documents(schema_info)
        
        # Also add helpful examples
        examples = self._get_query_examples()
        documents.extend(examples)
        
        self.vectorstore = FAISS.from_documents(documents, self.embeddings)
        
        # Save index
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        self.vectorstore.save_local(str(self.store_path))
        
        return self.vectorstore
    
    def load_index(self):
        """Load existing FAISS index."""
        if self.store_path.exists():
            self.vectorstore = FAISS.load_local(
                str(self.store_path),
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        return self.vectorstore
    
    def search(self, query: str, k: int = None) -> list[Document]:
        """Search for relevant schema information."""
        if self.vectorstore is None:
            self.load_index()
        
        if self.vectorstore is None:
            return []
        
        k = k or settings.top_k
        return self.vectorstore.similarity_search(query, k=k)
    
    def _get_query_examples(self) -> list[Document]:
        """Get example queries for better context."""
        examples = [
            Document(
                page_content="""
                Example: To get total revenue, join orders and order_items:
                SELECT SUM(oi.quantity * oi.unit_price) as total_revenue
                FROM order_items oi
                JOIN orders o ON oi.order_id = o.id
                WHERE o.status = 'delivered'
                """,
                metadata={"type": "example", "topic": "revenue"}
            ),
            Document(
                page_content="""
                Example: To get top products by sales:
                SELECT p.name, SUM(oi.quantity) as total_sold, SUM(oi.quantity * oi.unit_price) as revenue
                FROM products p
                JOIN order_items oi ON p.id = oi.product_id
                GROUP BY p.id, p.name
                ORDER BY revenue DESC
                LIMIT 10
                """,
                metadata={"type": "example", "topic": "products"}
            ),
            Document(
                page_content="""
                Example: To get customer order history:
                SELECT c.first_name, c.last_name, COUNT(o.id) as order_count, SUM(o.total_amount) as total_spent
                FROM customers c
                JOIN orders o ON c.id = o.customer_id
                GROUP BY c.id, c.first_name, c.last_name
                ORDER BY total_spent DESC
                """,
                metadata={"type": "example", "topic": "customers"}
            ),
            Document(
                page_content="""
                Example: To filter by date, use the order_date column:
                SELECT * FROM orders 
                WHERE order_date >= date('now', '-30 days')
                For last month: WHERE order_date >= date('now', 'start of month', '-1 month')
                """,
                metadata={"type": "example", "topic": "dates"}
            ),
        ]
        return examples


# Singleton instance
schema_store = SchemaVectorStore()
