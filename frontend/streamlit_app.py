"""Streamlit frontend for the SQL Agent."""

import streamlit as st
import httpx
import json

# Page config
st.set_page_config(
    page_title="SQL Agent",
    page_icon="🗃️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .sql-box {
        background-color: #1e1e1e;
        padding: 1rem;
        border-radius: 8px;
        font-family: monospace;
    }
    .result-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

# API URL
API_URL = "http://localhost:8000/api"

# Header
st.markdown('<p class="main-header">🗃️ Conversational SQL Agent</p>', unsafe_allow_html=True)
st.markdown("Ask questions about your database in plain English")

# Sidebar
with st.sidebar:
    st.header("📊 Database Info")
    
    # Fetch schema on load
    try:
        response = httpx.get(f"{API_URL}/schema", timeout=10.0)
        if response.status_code == 200:
            schema_data = response.json()
            st.success("✅ Connected to database")
            
            st.subheader("Tables")
            for table in schema_data.get("tables", []):
                st.code(table)
            
            with st.expander("View Full Schema"):
                st.text(schema_data.get("schema_info", ""))
        else:
            st.error("❌ Failed to fetch schema")
    except Exception as e:
        st.error(f"❌ Connection error: {e}")
        st.info("Make sure the API is running at http://localhost:8000")
    
    st.divider()
    
    st.header("💡 Example Queries")
    examples = [
        "Show all customers",
        "Top 5 products by revenue",
        "How many orders this month?",
        "Average order value",
        "Customers from Mumbai"
    ]
    for example in examples:
        if st.button(example, key=example):
            st.session_state.query_input = example

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Main chat interface
st.subheader("💬 Ask a Question")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.write(msg["content"])
        else:
            # Assistant response with SQL and result
            st.write(msg.get("response", ""))
            
            if msg.get("sql_query"):
                with st.expander("📝 SQL Query"):
                    st.code(msg["sql_query"], language="sql")
            
            if msg.get("execution_result") and msg["execution_result"].get("rows"):
                with st.expander(f"📊 Raw Data ({msg['execution_result'].get('row_count', 0)} rows)"):
                    import pandas as pd
                    df = pd.DataFrame(
                        msg["execution_result"]["rows"],
                        columns=msg["execution_result"]["columns"]
                    )
                    st.dataframe(df, use_container_width=True)

# Query input
query = st.chat_input("Ask a question about your data...")

# Handle example button clicks
if "query_input" in st.session_state:
    query = st.session_state.query_input
    del st.session_state.query_input

if query:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": query})
    
    with st.chat_message("user"):
        st.write(query)
    
    # Get response from API
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = httpx.post(
                    f"{API_URL}/query",
                    json={
                        "question": query,
                        "chat_history": st.session_state.chat_history
                    },
                    timeout=60.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Display response
                    st.write(result.get("response", "No response"))
                    
                    if result.get("sql_query"):
                        with st.expander("📝 SQL Query"):
                            st.code(result["sql_query"], language="sql")
                    
                    if result.get("execution_result", {}).get("rows"):
                        with st.expander(f"📊 Raw Data ({result['execution_result'].get('row_count', 0)} rows)"):
                            import pandas as pd
                            df = pd.DataFrame(
                                result["execution_result"]["rows"],
                                columns=result["execution_result"]["columns"]
                            )
                            st.dataframe(df, use_container_width=True)
                    
                    # Save to session
                    st.session_state.messages.append({
                        "role": "assistant",
                        "response": result.get("response", ""),
                        "sql_query": result.get("sql_query", ""),
                        "execution_result": result.get("execution_result", {})
                    })
                    
                    # Update chat history for context
                    st.session_state.chat_history.append({
                        "question": query,
                        "sql": result.get("sql_query", "")
                    })
                    # Keep only last 5
                    st.session_state.chat_history = st.session_state.chat_history[-5:]
                    
                else:
                    st.error(f"Error: {response.text}")
                    
            except Exception as e:
                st.error(f"Failed to get response: {e}")
                st.info("Make sure the API is running at http://localhost:8000")

# Footer
st.divider()
st.markdown(
    "Built with ❤️ using LangGraph, Google Gemini, FAISS, FastAPI, and Streamlit",
    help="A conversational SQL agent for natural language database queries"
)
