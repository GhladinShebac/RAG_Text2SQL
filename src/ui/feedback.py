"""
Feedback widget — collects star ratings, correctness toggles, and comments
for each query and persists them to a JSONL file.
"""

import json
import os
import datetime
import streamlit as st
from loguru import logger

from config.settings import FEEDBACK_FILE


def render_feedback(query_index: int) -> None:
    """
    Render an inline feedback form for a specific query.

    Parameters
    ----------
    query_index : int
        A unique index for this query so Streamlit widget keys don't collide.
    """
    key_prefix = f"fb_{query_index}"

    # Skip if already submitted
    if st.session_state.get(f"{key_prefix}_submitted", False):
        st.markdown(
            '<span style="color:#10b981;font-size:0.85rem;">'
            "✅ Thanks for your feedback!</span>",
            unsafe_allow_html=True,
        )
        return

    with st.expander("💬 Rate this response", expanded=False):
        col_rating, col_correct = st.columns([3, 2])

        with col_rating:
            rating = st.slider(
                "Rating",
                min_value=1,
                max_value=5,
                value=4,
                key=f"{key_prefix}_rating",
                help="1 = poor, 5 = excellent",
            )
            # Visual stars
            stars = "⭐" * rating + "☆" * (5 - rating)
            st.markdown(
                f'<span style="font-size:1.3rem;">{stars}</span>',
                unsafe_allow_html=True,
            )

        with col_correct:
            sql_correct = st.toggle(
                "Was the SQL correct?",
                value=True,
                key=f"{key_prefix}_correct",
            )

        comment = st.text_area(
            "Additional comments (optional)",
            key=f"{key_prefix}_comment",
            height=80,
            placeholder="Any suggestions or issues…",
        )

        if st.button("Submit feedback", key=f"{key_prefix}_submit"):
            _save_feedback(query_index, rating, sql_correct, comment)
            st.session_state[f"{key_prefix}_submitted"] = True
            st.success("Thank you — feedback recorded!")
            st.rerun()


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------


def _save_feedback(
    query_index: int,
    rating: int,
    sql_correct: bool,
    comment: str,
) -> None:
    """Append a JSONL entry to the feedback log file."""
    try:
        # Retrieve the matching response for context
        responses = st.session_state.get("responses", [])
        question = ""
        sql = ""
        if 0 <= query_index < len(responses):
            resp = responses[query_index]
            question = getattr(resp, "question", "")
            sql = getattr(resp, "optimized_sql", "") or getattr(
                resp, "sql", ""
            )

        os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)

        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "query_index": query_index,
            "question": question,
            "sql": sql,
            "rating": rating,
            "sql_correct": sql_correct,
            "comment": comment.strip(),
        }

        with open(FEEDBACK_FILE, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

        logger.info(f"Feedback saved for query #{query_index}")
    except Exception as exc:
        logger.warning(f"Failed to save feedback: {exc}")
