"""
Embedding Manager Module

Provides a singleton wrapper around HuggingFace sentence-transformer embeddings
so the model is loaded only once across the application lifetime.
"""

import logging

from config.settings import EMBEDDING_MODEL

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """Singleton manager for the HuggingFace embedding model.
    
    Ensures the (potentially large) sentence-transformer model is loaded into
    memory only once and reused across all callers.
    """

    _instance = None
    _embeddings = None

    @classmethod
    def get_embeddings(cls):
        """Return the shared HuggingFaceEmbeddings instance.
        
        On first call the model specified by ``EMBEDDING_MODEL`` is downloaded
        (if necessary) and loaded onto the CPU with normalised embeddings.
        Subsequent calls return the cached instance immediately.
        
        Returns:
            HuggingFaceEmbeddings: Ready-to-use embedding model.
        """
        if cls._embeddings is None:
            logger.info("Loading embedding model '%s' …", EMBEDDING_MODEL)
            from langchain_huggingface import HuggingFaceEmbeddings

            cls._embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={"device": "cpu"},
                encode_kwargs={"normalize_embeddings": True},
            )
            logger.info("Embedding model loaded successfully.")
        return cls._embeddings

    @classmethod
    def reset(cls):
        """Reset the singleton (useful for testing or model hot-swap)."""
        cls._embeddings = None
        cls._instance = None
        logger.info("EmbeddingManager reset.")
