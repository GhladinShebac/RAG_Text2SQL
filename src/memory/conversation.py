"""
Conversation Memory
Manages multi-turn conversational context using Streamlit session state
and LangChain message formats for SQL generation context.
"""

import datetime
import streamlit as st
from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from config.settings import MEMORY_WINDOW_SIZE


class ConversationMemory:
    """Manages conversation history with LangChain message format.

    Maintains three parallel stores in Streamlit session state:
    - messages: For UI display (role/content dicts).
    - chat_history: LangChain HumanMessage/AIMessage list for prompt context.
    - query_history: Full timestamped records of every interaction.
    """

    def __init__(self, window_size: int = None):
        self.window_size = window_size or MEMORY_WINDOW_SIZE

    def init_session(self):
        """Initialize session state for memory. Safe to call multiple times."""
        if 'messages' not in st.session_state:
            st.session_state.messages = []  # For UI display
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []  # LangChain message format
        if 'query_history' not in st.session_state:
            st.session_state.query_history = []  # Full query records

    def add_interaction(self, question: str, sql: str, result_summary: str, explanation: str = ''):
        """Add a complete Q&A interaction to all memory stores.

        Args:
            question: The user's natural language question.
            sql: The generated SQL query.
            result_summary: Natural language summary of the query results.
            explanation: Optional English explanation of the SQL.
        """
        # Add to UI messages
        st.session_state.messages.append({'role': 'user', 'content': question})
        st.session_state.messages.append({
            'role': 'assistant',
            'content': result_summary,
            'sql': sql,
            'explanation': explanation
        })

        # Add to LangChain chat history (for context in SQL generation)
        st.session_state.chat_history.append(HumanMessage(content=question))
        st.session_state.chat_history.append(
            AIMessage(content=f'SQL: {sql}\nResult: {result_summary}')
        )

        # Trim to window size
        max_messages = self.window_size * 2  # pairs
        if len(st.session_state.chat_history) > max_messages:
            st.session_state.chat_history = st.session_state.chat_history[-max_messages:]

        # Add to query history
        st.session_state.query_history.append({
            'timestamp': datetime.datetime.now().isoformat(),
            'question': question,
            'sql': sql,
            'summary': result_summary
        })

    def get_chat_history(self) -> List:
        """Get LangChain-formatted chat history for prompts.

        Returns:
            List of HumanMessage/AIMessage objects within the configured window.
        """
        return st.session_state.get('chat_history', [])

    def get_display_messages(self) -> List[Dict]:
        """Get messages for UI display.

        Returns:
            List of role/content dicts for rendering in the Streamlit chat UI.
        """
        return st.session_state.get('messages', [])

    def get_query_history(self) -> List[Dict]:
        """Get full query history with timestamps.

        Returns:
            List of dicts with timestamp, question, sql, and summary fields.
        """
        return st.session_state.get('query_history', [])

    def clear(self):
        """Clear all conversation history."""
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.session_state.query_history = []
