"""
Simple authentication module for the Streamlit UI.
Provides login/logout functionality with hardcoded user credentials.
"""

import streamlit as st

# Hardcoded users: username -> (password, role)
_USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "user": {"password": "user123", "role": "user"},
}


def login() -> None:
    """
    Render a styled Streamlit login form.
    On successful authentication, sets session_state['user'] and
    session_state['role'], then triggers a rerun.
    """
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0 1rem 0;">
            <h1 style="font-size: 2.2rem;">🔐 Login to AI Data Assistant</h1>
            <p style="color: #888; font-size: 1rem;">
                Enter your credentials to continue
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input(
            "Password", type="password", placeholder="Enter password"
        )
        submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            if username in _USERS and _USERS[username]["password"] == password:
                st.session_state["user"] = username
                st.session_state["role"] = _USERS[username]["role"]
                st.rerun()
            else:
                st.error("❌ Invalid username or password.")


def logout() -> None:
    """Clear all session state and trigger a rerun to show the login page."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()


def is_authenticated() -> bool:
    """Return True if the current session has a logged-in user."""
    return "user" in st.session_state


def get_current_user() -> str:
    """Return the username of the currently logged-in user, or empty string."""
    return st.session_state.get("user", "")
