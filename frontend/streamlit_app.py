"""Streamlit frontend for the SQL Agent."""

import streamlit as st
import httpx
import pandas as pd

# Page config
st.set_page_config(
    page_title="SQL Agent",
    page_icon="🗃️",
    layout="wide"
)

# API URL
API_URL = "http://localhost:8000/api"

# Title
st.title("🗃️ Conversational SQL Agent")
st.write("Ask questions about your database in plain English")

# Sidebar
with st.sidebar:
    st.header("📊 Database Info")
    
    # Fetch schema on load
    try:
        response = httpx.get(f"{API_URL}/schema", timeout=10.0)
        if response.status_code == 200:
            schema_data = response.json()
            st.success("Connected to database")
            
            st.subheader("Tables")
            for table in schema_data.get("tables", []):
                st.code(table)
            
            with st.expander("View Full Schema"):
                st.text(schema_data.get("schema_info", ""))
        else:
            st.error("Failed to fetch schema")
    except Exception as e:
        st.error(f"Connection error: {e}")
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
            st.write(msg.get("response", ""))
            
            if msg.get("sql_query"):
                with st.expander("SQL Query"):
                    st.code(msg["sql_query"], language="sql")
            
            if msg.get("execution_result") and msg["execution_result"].get("rows"):
                with st.expander(f"Data ({msg['execution_result'].get('row_count', 0)} rows)"):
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
                        with st.expander("SQL Query"):
                            st.code(result["sql_query"], language="sql")
                    
                    if result.get("execution_result", {}).get("rows"):
                        with st.expander(f"Data ({result['execution_result'].get('row_count', 0)} rows)"):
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
st.caption("Built with LangGraph, Google Gemini, FAISS, FastAPI, and Streamlit")
