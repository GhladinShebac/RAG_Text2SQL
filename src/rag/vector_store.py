"""
Vector Store Manager Module

Manages a FAISS vector index for schema documents — building, persisting,
loading, and detecting when a rebuild is needed via schema hashing.
"""

import hashlib
import json
import logging
import os
from typing import List, Optional

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from config.settings import FAISS_INDEX_PATH
from src.rag.embeddings import EmbeddingManager
from src.database.schema_extractor import SchemaInfo

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Manages building, saving, loading, and cache-invalidation of a FAISS index.
    
    The index is persisted to disk so it survives application restarts.
    A lightweight MD5 hash of table/column names is stored alongside the index
    so the system can detect schema changes and trigger a rebuild automatically.
    """

    def __init__(self, index_path: Optional[str] = None):
        """
        Args:
            index_path: Directory path for persisting the FAISS index.
                        Defaults to ``FAISS_INDEX_PATH`` from config.
        """
        self.index_path: str = index_path or FAISS_INDEX_PATH
        self.vector_store: Optional[FAISS] = None

    # ------------------------------------------------------------------
    # Build & persist
    # ------------------------------------------------------------------

    def build_index(
        self,
        documents: List[Document],
        schema_info: SchemaInfo,
    ) -> FAISS:
        """Build a FAISS index from documents and persist to disk.
        
        Args:
            documents: LangChain Document objects to embed and index.
            schema_info: The schema used to generate documents (for hashing).
            
        Returns:
            The newly created FAISS vector store.
        """
        embeddings = EmbeddingManager.get_embeddings()
        logger.info(
            "Building FAISS index from %d documents …", len(documents)
        )
        self.vector_store = FAISS.from_documents(documents, embeddings)
        self._save_index()
        self._save_hash(schema_info)
        logger.info("FAISS index built and saved to '%s'.", self.index_path)
        return self.vector_store

    # ------------------------------------------------------------------
    # Load
    # ------------------------------------------------------------------

    def load_index(self) -> Optional[FAISS]:
        """Load an existing FAISS index from disk.
        
        Returns:
            The loaded FAISS vector store, or ``None`` if no index exists.
        """
        if os.path.exists(self.index_path):
            embeddings = EmbeddingManager.get_embeddings()
            self.vector_store = FAISS.load_local(
                self.index_path,
                embeddings,
                allow_dangerous_deserialization=True,
            )
            logger.info("FAISS index loaded from '%s'.", self.index_path)
            return self.vector_store
        logger.warning("No FAISS index found at '%s'.", self.index_path)
        return None

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def _save_index(self) -> None:
        """Persist the current vector store to disk."""
        if self.vector_store is not None:
            parent_dir = os.path.dirname(self.index_path)
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)
            self.vector_store.save_local(self.index_path)

    # ------------------------------------------------------------------
    # Schema-change detection
    # ------------------------------------------------------------------

    def needs_rebuild(self, schema_info: SchemaInfo) -> bool:
        """Check whether the persisted index is stale.
        
        Compares an MD5 hash of the current schema's table and column names
        against the hash stored on disk.
        
        Args:
            schema_info: Current database schema.
            
        Returns:
            ``True`` if the index should be rebuilt.
        """
        current_hash = self._compute_schema_hash(schema_info)
        hash_file = self.index_path + ".hash"
        if os.path.exists(hash_file):
            with open(hash_file, "r", encoding="utf-8") as fh:
                stored_hash = fh.read().strip()
            needs = current_hash != stored_hash
            if needs:
                logger.info("Schema hash mismatch — rebuild required.")
            return needs
        logger.info("No stored schema hash found — rebuild required.")
        return True

    def _save_hash(self, schema_info: SchemaInfo) -> None:
        """Persist the schema hash alongside the index."""
        hash_file = self.index_path + ".hash"
        parent_dir = os.path.dirname(hash_file)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        with open(hash_file, "w", encoding="utf-8") as fh:
            fh.write(self._compute_schema_hash(schema_info))
        logger.debug("Schema hash saved to '%s'.", hash_file)

    @staticmethod
    def _compute_schema_hash(schema_info: SchemaInfo) -> str:
        """Compute an MD5 digest of table names and their column names."""
        schema_dict = {
            table_name: [col.name for col in table_info.columns]
            for table_name, table_info in schema_info.tables.items()
        }
        schema_str = json.dumps(schema_dict, sort_keys=True)
        return hashlib.md5(schema_str.encode("utf-8")).hexdigest()
