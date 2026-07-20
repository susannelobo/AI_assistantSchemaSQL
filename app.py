import os
import streamlit as st
import sqlalchemy as sa
from schema_extractor import SchemaExtractor
from schema_chat import SchemaChatBot
from sql_optimizer import SqlOptimizer

# Set page configuration
st.set_page_config(page_title="AI Schema Assistant", layout="wide")

# 1. Initialize State & Data Pipeline
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///sample.db") 
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-key-here")

@st.cache_resource
def init_engines():
    """Extracts schema once and caches engines for speed."""
    extractor = SchemaExtractor(DATABASE_URL)
    raw_meta = extractor.extract_schema_metadata()
    schema_text = extractor.format_schema_for_llm(raw_meta)
    
    chatbot = SchemaChatBot(api_key=OPENAI_API_KEY, schema_text=schema_text)
    optimizer = SqlOptimizer(api_key=OPENAI_API_KEY, schema_text=schema_text)
    return chatbot, optimizer, schema_text

try:
    chatbot, optimizer, extracted_schema = init_engines()
except Exception as e:
    st.error(f"Failed to initialize database connection: {e}")
    st.stop()

# 2. Sidebar Configuration & Raw Metadata View
st.sidebar.title("Database Core")
st.sidebar.success("Connected to Database")
with st.sidebar.expander("View Extracted Schema Text"):
    st.code(extracted_schema, language="text")

# 3. Main Dashboard Layout
st.title("AI Schema Assistant and Optimizer")
st.caption("Inspect relationships, query data structures, and optimize raw SQL seamlessly.")

tab1, tab2 = st.tabs(["Schema Exploration Chat", "SQL Query Optimizer"])

# --- TAB 1: SCHEMA CHAT ENGINE ---
with tab1:
    st.subheader("Database Schema Q&A")
    
    # Pre-defined set of quick questions
    preset_questions = [
        "-- Select a quick question --",
        "How are users and orders connected?",
        "What columns are available in the order_items table and what are their data types?",
        "Which columns are required (NOT NULL) when creating a new user?",
        "Is there a direct relationship between users and order_items?"
    ]
    
    selected_preset = st.selectbox("Quick Questions:", preset_questions)
    user_query = st.text_input("Or type your own custom question here:", placeholder="e.g., Explain the primary key of orders...")
    
    # Determine what question to run
    final_question = ""
    if selected_preset != "-- Select a quick question --":
        final_question = selected_preset
    if user_query:
        final_question = user_query

    if st.button("Ask Assistant", type="primary"):
        if final_question:
            with st.spinner("Analyzing schema context..."):
                reply = chatbot.ask(final_question)
                st.markdown("### Assistant Response:")
                st.info(reply)
        else:
            st.warning("Please choose a quick question or enter your own query.")

# --- TAB 2: SQL OPTIMIZER ENGINE ---
with tab2:
    st.subheader("SQL Performance Optimizer")
    st.write("Paste your raw SQL query below to evaluate its structure against constraints and index recommendations.")
    
    # Default slow query placeholder to guide the user
    sample_slow_sql = "SELECT email, (SELECT SUM(total_amount) FROM orders WHERE orders.user_id = users.user_id) FROM users WHERE status = 'active';"
    
    raw_sql_input = st.text_area("Paste Raw SQL:", value=sample_slow_sql, height=150)
    
    if st.button("Optimize Query", type="primary"):
        if raw_sql_input.strip():
            with st.spinner("Analyzing index profiles and bottlenecks..."):
                optimization_report = optimizer.optimize(raw_sql_input)
                st.markdown("### Optimization Report")
                st.markdown(optimization_report)
        else:
            st.warning("Please provide a valid SQL string to optimize.")