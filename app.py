"""
AI Data Assistant — main Streamlit entry point.

Run with:  streamlit run app.py
"""

import streamlit as st
import sys
import os

# ---------------------------------------------------------------------------
# Ensure project root is on sys.path so absolute imports work everywhere.
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import APP_TITLE, APP_ICON
from src.auth.auth import login, is_authenticated
from src.ui.styles import inject_custom_css
from src.ui.sidebar import render_sidebar
from src.ui.chat import render_chat
from src.memory.conversation import ConversationMemory

# ---------------------------------------------------------------------------
# Page configuration (must be the first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Data Assistant",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
inject_custom_css()

# ---------------------------------------------------------------------------
# Conversation memory (session-scoped)
# ---------------------------------------------------------------------------
memory = ConversationMemory()
memory.init_session()

# ---------------------------------------------------------------------------
# Authentication gate
# ---------------------------------------------------------------------------
if not is_authenticated():
    login()
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
render_sidebar(memory)

# ---------------------------------------------------------------------------
# Main content area
# ---------------------------------------------------------------------------
st.markdown(
    f'<h1 class="app-title">{APP_TITLE}</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="app-subtitle">'
    "Ask questions about your data in natural language"
    "</p>",
    unsafe_allow_html=True,
)

if "agent" in st.session_state:
    render_chat(st.session_state["agent"], memory)
else:
    # ---- Welcome / onboarding state ----
    st.info("👈 Connect to a database using the sidebar to get started.")
    st.markdown("")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🧠</div>
                <div class="feature-title">AI-Powered SQL</div>
                <div class="feature-desc">
                    Natural language to SQL using LLMs with Groq or Ollama.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🔍</div>
                <div class="feature-title">Smart Schema RAG</div>
                <div class="feature-desc">
                    Automatic schema-aware retrieval via FAISS for accurate context.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🛡️</div>
                <div class="feature-title">SQL Validation</div>
                <div class="feature-desc">
                    Built-in safety checks, optimization, and detailed explanations.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )