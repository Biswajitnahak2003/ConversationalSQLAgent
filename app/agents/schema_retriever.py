"""Schema retriever agent - retrieves relevant schema context using RAG."""

from app.rag.vectorstore import schema_store
from app.agents.state import AgentState


def retrieve_schema(state: AgentState) -> dict:
    """
    Retrieve relevant schema information based on the user question.
    
    Uses FAISS vector search to find relevant tables and examples.
    """
    question = state["question"]
    
    # Search for relevant schema info
    docs = schema_store.search(question, k=5)
    
    if not docs:
        # Try to load index if not loaded
        schema_store.load_index()
        docs = schema_store.search(question, k=5)
    
    # Combine retrieved documents
    schema_context = "\n\n".join([doc.page_content for doc in docs])
    
    return {"schema_context": schema_context}
