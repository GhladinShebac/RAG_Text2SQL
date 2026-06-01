"""
LLM Provider Factory
Supports Groq (cloud) and Ollama (local) backends via LangChain.
"""

from config.settings import (
    LLM_PROVIDER, GROQ_API_KEY, GROQ_MODEL,
    OLLAMA_MODEL, OLLAMA_BASE_URL,
    LLM_TEMPERATURE, LLM_MAX_TOKENS
)


def get_llm(provider: str = None, temperature: float = None, max_tokens: int = None):
    """Factory function to get LLM instance.

    Args:
        provider: 'groq' or 'ollama'. Defaults to config setting.
        temperature: Sampling temperature. Defaults to config setting.
        max_tokens: Max output tokens. Defaults to config setting.

    Returns:
        A LangChain LLM/ChatModel instance.

    Raises:
        ValueError: If provider is unknown or required API key is missing.
    """
    provider = provider or LLM_PROVIDER
    temp = temperature if temperature is not None else LLM_TEMPERATURE
    tokens = max_tokens or LLM_MAX_TOKENS

    if provider == 'groq':
        from langchain_groq import ChatGroq
        if not GROQ_API_KEY:
            raise ValueError('GROQ_API_KEY not set. Add it to .env file.')
        return ChatGroq(
            model=GROQ_MODEL,
            api_key=GROQ_API_KEY,
            temperature=temp,
            max_tokens=tokens
        )
    elif provider == 'ollama':
        from langchain_community.llms import Ollama
        return Ollama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=temp
        )
    else:
        raise ValueError(f'Unknown LLM provider: {provider}')


def test_llm_connection(provider: str = None) -> tuple[bool, str]:
    """Test if LLM is accessible.

    Args:
        provider: Provider to test. Defaults to config setting.

    Returns:
        Tuple of (success: bool, message: str).
    """
    try:
        llm = get_llm(provider)
        response = llm.invoke('Say hello in one word.')
        return True, 'LLM connection successful'
    except Exception as e:
        return False, f'LLM connection failed: {str(e)}'
