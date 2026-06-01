"""
Centralized configuration module.
Loads all environment variables with sensible defaults using python-dotenv.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _get_env(key: str, default: str = "") -> str:
    """Get environment variable with a default."""
    return os.getenv(key, default)


def _get_env_int(key: str, default: int = 0) -> int:
    """Get environment variable as integer with a default."""
    try:
        return int(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default


def _get_env_float(key: str, default: float = 0.0) -> float:
    """Get environment variable as float with a default."""
    try:
        return float(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default


# ---------------------------------------------------------------------------
# LLM Configuration
# ---------------------------------------------------------------------------
LLM_PROVIDER: str = _get_env("LLM_PROVIDER", "groq")
GROQ_API_KEY: str = _get_env("GROQ_API_KEY", "")
GROQ_MODEL: str = _get_env("GROQ_MODEL", "llama-3.3-70b-versatile")
OLLAMA_MODEL: str = _get_env("OLLAMA_MODEL", "llama3")
OLLAMA_BASE_URL: str = _get_env("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_TEMPERATURE: float = _get_env_float("LLM_TEMPERATURE", 0.1)
LLM_MAX_TOKENS: int = _get_env_int("LLM_MAX_TOKENS", 2048)

# ---------------------------------------------------------------------------
# Embedding Model
# ---------------------------------------------------------------------------
EMBEDDING_MODEL: str = _get_env("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# ---------------------------------------------------------------------------
# FAISS / RAG
# ---------------------------------------------------------------------------
FAISS_INDEX_PATH: str = _get_env("FAISS_INDEX_PATH", "data/faiss_index")
RAG_TOP_K: int = _get_env_int("RAG_TOP_K", 3)

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
DB_HOST: str = _get_env("DB_HOST", "localhost")
DB_USER: str = _get_env("DB_USER", "root")
DB_PASSWORD: str = _get_env("DB_PASSWORD", "")
DB_NAME: str = _get_env("DB_NAME", "company_db")

# ---------------------------------------------------------------------------
# SQL Safety – blocked keywords (read-only enforcement)
# ---------------------------------------------------------------------------
BLOCKED_KEYWORDS: list = [
    "DROP",
    "DELETE",
    "TRUNCATE",
    "ALTER",
    "UPDATE",
    "INSERT",
    "GRANT",
    "REVOKE",
    "CREATE",
]

# ---------------------------------------------------------------------------
# Result / Query Limits
# ---------------------------------------------------------------------------
MAX_RESULT_ROWS: int = _get_env_int("MAX_RESULT_ROWS", 500)
DEFAULT_LIMIT: int = _get_env_int("DEFAULT_LIMIT", 100)

# ---------------------------------------------------------------------------
# Conversation Memory
# ---------------------------------------------------------------------------
MEMORY_WINDOW_SIZE: int = _get_env_int("MEMORY_WINDOW_SIZE", 10)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
LOG_DIR: str = "logs"
LOG_FILE: str = "logs/queries.jsonl"
FEEDBACK_FILE: str = "logs/feedback.jsonl"

# ---------------------------------------------------------------------------
# App UI
# ---------------------------------------------------------------------------
APP_TITLE: str = "🤖 AI Data Assistant"
APP_ICON: str = "🤖"
