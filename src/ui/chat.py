"""
Chat interface — renders conversation history, processes new questions, and
displays rich responses with SQL details, dashboards, and feedback widgets.
"""

import streamlit as st
from loguru import logger

from src.pipeline.agent import QueryAgent, AgentResponse
from src.memory.conversation import ConversationMemory
from src.ui.dashboard import render_dashboard
from src.ui.feedback import render_feedback


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def render_chat(agent: QueryAgent, memory: ConversationMemory) -> None:
    """
    Full chat UI: history replay, input handling, and response rendering.

    All responses are persisted in ``st.session_state["responses"]`` so they
    survive Streamlit reruns.
    """
    # Ensure response store exists
    if "responses" not in st.session_state:
        st.session_state["responses"] = []

    # ----- Render conversation history -----
    _render_history(memory)

    # ----- Chat input -----
    question = st.chat_input(
        "Ask a question about your data…", key="chat_input"
    )

    if question:
        _handle_question(question, agent, memory)


# ---------------------------------------------------------------------------
# History rendering
# ---------------------------------------------------------------------------


def _render_history(memory: ConversationMemory) -> None:
    """Replay all stored messages so the conversation persists across reruns."""
    messages = memory.get_display_messages()
    responses = st.session_state.get("responses", [])

    # We'll track which assistant response index we're on
    resp_idx = 0

    for msg in messages:
        role = msg.get("role", "user")

        if role == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(msg.get("content", ""))
        else:
            # Assistant message — pair with the stored AgentResponse
            with st.chat_message("assistant", avatar="🤖"):
                resp = responses[resp_idx] if resp_idx < len(responses) else None

                if resp and resp.success:
                    _render_success_response(resp, resp_idx)
                elif resp and not resp.success:
                    _render_error_response(resp)
                else:
                    # Fallback: just show the text
                    st.markdown(msg.get("content", ""))

                resp_idx += 1


# ---------------------------------------------------------------------------
# Handling new questions
# ---------------------------------------------------------------------------


def _handle_question(
    question: str,
    agent: QueryAgent,
    memory: ConversationMemory,
) -> None:
    """Process a new user question through the agent pipeline."""
    # Show user message
    with st.chat_message("user", avatar="👤"):
        st.markdown(question)

    # Process
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🧠 Analyzing your question…"):
            response: AgentResponse = agent.process_question(
                question, memory.get_chat_history()
            )

        if response.success:
            # Store response
            st.session_state["responses"].append(response)
            query_idx = len(st.session_state["responses"]) - 1

            # Add to conversation memory
            result_summary_text = response.result_summary or (
                f"Query returned {len(response.dataframe)} rows."
                if response.dataframe is not None
                else ""
            )
            memory.add_interaction(
                question=question,
                sql=response.optimized_sql or response.sql,
                result_summary=result_summary_text,
                explanation=response.explanation,
            )

            _render_success_response(response, query_idx)
        else:
            # Still store so index stays in sync
            st.session_state["responses"].append(response)
            memory.add_interaction(
                question=question,
                sql=response.sql,
                result_summary=f"Error: {response.error}",
            )
            _render_error_response(response)


# ---------------------------------------------------------------------------
# Response renderers
# ---------------------------------------------------------------------------


def _render_success_response(response: AgentResponse, query_idx: int) -> None:
    """Render a successful agent response with full details."""

    # --- Result summary ---
    st.markdown(response.result_summary)

    # --- Execution time pill ---
    st.markdown(
        f'<div class="exec-time-pill">⚡ {response.execution_time_ms:.0f} ms</div>',
        unsafe_allow_html=True,
    )

    # --- SQL Details expander ---
    with st.expander("🔍 SQL Details", expanded=False):
        # Generated SQL
        st.markdown('<div class="sql-detail-label">Generated SQL</div>', unsafe_allow_html=True)
        st.code(response.sql, language="sql")

        if response.optimized_sql and response.optimized_sql != response.sql:
            st.markdown('<div class="sql-detail-label">Optimized SQL</div>', unsafe_allow_html=True)
            st.code(response.optimized_sql, language="sql")

        # Explanation
        if response.explanation:
            st.markdown('<div class="sql-detail-label">Explanation</div>', unsafe_allow_html=True)
            st.markdown(response.explanation)

        # Tables used
        if response.tables_used:
            st.markdown('<div class="sql-detail-label">Tables Used</div>', unsafe_allow_html=True)
            st.markdown(
                " · ".join(f"`{t}`" for t in response.tables_used)
            )

        # Optimization suggestions
        if response.optimization_suggestions:
            st.markdown('<div class="sql-detail-label">Optimization Suggestions</div>', unsafe_allow_html=True)
            for sug in response.optimization_suggestions:
                st.markdown(f"- 💡 {sug}")

        # Validation warnings
        if response.validation_warnings:
            st.markdown('<div class="sql-detail-label">Validation Warnings</div>', unsafe_allow_html=True)
            for warn in response.validation_warnings:
                st.warning(warn, icon="⚠️")

        # Copy SQL button
        st.code(response.optimized_sql or response.sql, language="sql")

    # --- Dataframe ---
    if response.dataframe is not None and not response.dataframe.empty:
        with st.expander("📋 Data Table", expanded=True):
            st.dataframe(
                response.dataframe,
                use_container_width=True,
                height=min(400, 35 * len(response.dataframe) + 38),
            )

        # --- Dashboard ---
        with st.expander("📊 Dashboard", expanded=True):
            render_dashboard(response.dataframe)

    # --- Feedback ---
    render_feedback(query_idx)


def _render_error_response(response: AgentResponse) -> None:
    """Render an error response with details."""
    st.error(f"❌ {response.error}", icon="🚫")

    if response.sql:
        with st.expander("🔍 Attempted SQL"):
            st.code(response.sql, language="sql")

    if response.validation_warnings:
        for warn in response.validation_warnings:
            st.warning(warn, icon="⚠️")

    st.markdown(
        f'<div class="exec-time-pill">⚡ {response.execution_time_ms:.0f} ms</div>',
        unsafe_allow_html=True,
    )
