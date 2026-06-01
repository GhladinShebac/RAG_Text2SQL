"""
Sidebar — database connection, schema browser, LLM provider selector,
query history, and user controls.
"""

import streamlit as st
from loguru import logger

from src.database.connection import DatabaseManager
from src.database.schema_extractor import SchemaExtractor
from src.pipeline.agent import QueryAgent
from src.memory.conversation import ConversationMemory
from src.auth.auth import logout, get_current_user


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def render_sidebar(memory: ConversationMemory) -> None:
    """Build the full sidebar UI."""
    with st.sidebar:
        _render_header()
        st.markdown("---")
        _render_connection_section()
        st.markdown("---")
        _render_schema_browser()
        st.markdown("---")
        _render_llm_provider()
        st.markdown("---")
        _render_query_history(memory)
        st.markdown("---")
        _render_controls(memory)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------


def _render_header() -> None:
    st.markdown(
        """
        <div style="text-align:center;padding:0.6rem 0 0.2rem;">
            <span style="font-size:2.4rem;">🤖</span>
            <h2 style="margin:0.2rem 0 0;font-weight:700;
                        letter-spacing:-0.02em;">AI Data Assistant</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user = get_current_user()
    if user:
        initial = user[0].upper() if user else "?"
        st.markdown(
            f"""
            <div class="user-badge">
                <div class="user-avatar">{initial}</div>
                <span>{user}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Connection
# ---------------------------------------------------------------------------


def _render_connection_section() -> None:
    st.markdown("### 🔌 Database Connection")

    # Show current status
    is_connected = st.session_state.get("db_connected", False)
    if is_connected:
        st.markdown(
            '<div class="status-connected">'
            '<span class="status-dot green"></span> Connected'
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="status-disconnected">'
            '<span class="status-dot red"></span> Disconnected'
            "</div>",
            unsafe_allow_html=True,
        )

    with st.expander("Connection settings", expanded=not is_connected):
        host = st.text_input(
            "Host", value="localhost", key="db_host"
        )
        col_port, col_user = st.columns(2)
        with col_port:
            port = st.number_input(
                "Port", value=3306, min_value=1, max_value=65535, key="db_port"
            )
        with col_user:
            user = st.text_input("User", value="root", key="db_user")

        password = st.text_input(
            "Password", type="password", key="db_password"
        )
        database = st.text_input("Database", key="db_database")

        if st.button("🔗 Connect", use_container_width=True, key="btn_connect"):
            _handle_connect(host, int(port), user, password, database)


def _handle_connect(
    host: str, port: int, user: str, password: str, database: str
) -> None:
    """Create DatabaseManager, QueryAgent, initialise schema, store in session."""
    if not database:
        st.error("Please enter a database name.")
        return

    with st.spinner("Connecting & indexing schema…"):
        try:
            db = DatabaseManager(
                host=host, user=user, password=password,
                database=database, port=port,
            )
            db.connect()

            agent = QueryAgent(db)
            schema_info = agent.initialize()

            # Persist to session state
            st.session_state["db_manager"] = db
            st.session_state["agent"] = agent
            st.session_state["schema_info"] = schema_info
            st.session_state["db_connected"] = True

            st.success(
                f"Connected to **{database}** — "
                f"{len(schema_info.get_table_names())} tables indexed."
            )
            st.rerun()

        except Exception as exc:
            logger.error(f"Connection failed: {exc}")
            st.session_state["db_connected"] = False
            st.error(f"Connection failed: {exc}")


# ---------------------------------------------------------------------------
# Schema browser
# ---------------------------------------------------------------------------


def _render_schema_browser() -> None:
    schema_info = st.session_state.get("schema_info")
    if schema_info is None:
        return

    st.markdown("### 📊 Schema Browser")

    for table_name in sorted(schema_info.get_table_names()):
        table = schema_info.get_table(table_name)
        row_label = f"{table.row_count:,} rows" if table.row_count else ""
        with st.expander(f"🗂️ {table_name}  `{row_label}`"):
            for col in table.columns:
                badges = ""
                if col.is_primary_key:
                    badges += (
                        ' <span class="schema-table-badge badge-pk">PK</span>'
                    )
                if col.is_foreign_key:
                    fk_ref = f" → {col.foreign_key_ref}" if col.foreign_key_ref else ""
                    badges += (
                        f' <span class="schema-table-badge badge-fk">FK{fk_ref}</span>'
                    )
                if col.is_nullable == "YES":
                    badges += (
                        ' <span class="schema-table-badge badge-nullable">NULL</span>'
                    )
                st.markdown(
                    f"**`{col.name}`** · `{col.data_type}`{badges}",
                    unsafe_allow_html=True,
                )


# ---------------------------------------------------------------------------
# LLM provider selector
# ---------------------------------------------------------------------------


def _render_llm_provider() -> None:
    st.markdown("### 🧠 LLM Provider")

    provider = st.radio(
        "Provider",
        options=["Groq", "Ollama"],
        index=0,
        key="llm_provider",
        horizontal=True,
        label_visibility="collapsed",
    )

    if provider == "Groq":
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            key="groq_api_key",
            placeholder="gsk_…",
        )
        if api_key:
            st.session_state["GROQ_API_KEY"] = api_key
            import os
            os.environ["GROQ_API_KEY"] = api_key
    else:
        st.caption("Make sure Ollama is running locally.")


# ---------------------------------------------------------------------------
# Query history
# ---------------------------------------------------------------------------


def _render_query_history(memory: ConversationMemory) -> None:
    st.markdown("### 🕘 Query History")

    history = memory.get_query_history()
    if not history:
        st.caption("No queries yet.")
        return

    for idx, item in enumerate(history[-10:][::-1]):
        question = item.get("question", item) if isinstance(item, dict) else str(item)
        truncated = (question[:60] + "…") if len(question) > 60 else question
        st.markdown(
            f'<div class="history-item" title="{question}">{truncated}</div>',
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------------


def _render_controls(memory: ConversationMemory) -> None:
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear chat", use_container_width=True, key="btn_clear"):
            memory.clear()
            st.session_state.pop("responses", None)
            st.rerun()
    with col2:
        if st.button("🚪 Logout", use_container_width=True, key="btn_logout"):
            logout()
            st.rerun()
