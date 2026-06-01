"""
Schema Retriever Module

High-level orchestrator that ties together the schema chunker, embedding
manager, and FAISS vector store to provide a simple retrieval interface
for the rest of the application.
"""

import logging
from typing import List, Optional, Tuple

from config.settings import RAG_TOP_K
from src.database.schema_extractor import SchemaInfo
from src.rag.schema_chunker import SchemaChunker
from src.rag.vector_store import VectorStoreManager

logger = logging.getLogger(__name__)


class SchemaRetriever:
    """Main retrieval interface for schema-aware RAG.
    
    Orchestrates:
    1. **Indexing** — chunking a ``SchemaInfo`` into Documents and building
       a FAISS index (only when the schema has changed).
    2. **Retrieval** — finding the most relevant schema documents for a
       user question via semantic similarity search.
    """

    def __init__(self, index_path: Optional[str] = None):
        """
        Args:
            index_path: Optional override for the FAISS index directory.
        """
        self.chunker = SchemaChunker()
        self.store_manager = VectorStoreManager(index_path)
        self.top_k: int = RAG_TOP_K

    # ------------------------------------------------------------------
    # Indexing
    # ------------------------------------------------------------------

    def index_schema(self, schema_info: SchemaInfo) -> None:
        """Build or rebuild the FAISS index from the given schema.
        
        The index is only rebuilt when the schema hash differs from the
        previously stored hash, avoiding unnecessary recomputation.
        
        Args:
            schema_info: The full database schema to index.
        """
        if self.store_manager.needs_rebuild(schema_info):
            logger.info(
                "Schema change detected — rebuilding FAISS index for '%s' …",
                schema_info.database_name,
            )
            documents = self.chunker.chunk_schema(schema_info)
            self.store_manager.build_index(documents, schema_info)
            logger.info(
                "FAISS index rebuilt with %d documents.", len(documents)
            )
        else:
            logger.info("FAISS index is up-to-date — skipping rebuild.")
            # Ensure the store is loaded into memory if not already
            if self.store_manager.vector_store is None:
                self.store_manager.load_index()

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def retrieve(
        self,
        question: str,
        top_k: Optional[int] = None,
    ) -> Tuple[str, List[str]]:
        """Retrieve relevant schema context for a natural-language question.
        
        Args:
            question: The user's question (e.g. "show total sales by region").
            top_k: Number of documents to return (defaults to ``RAG_TOP_K``).
            
        Returns:
            A tuple of ``(context_string, table_names_list)`` where
            *context_string* is the concatenated page content of the top-k
            matching documents and *table_names_list* contains the
            corresponding table names.
        """
        k = top_k or self.top_k

        store = self.store_manager.vector_store
        if store is None:
            store = self.store_manager.load_index()
        if store is None:
            logger.warning("No FAISS index available for retrieval.")
            return "No schema indexed yet.", []

        docs = store.similarity_search(question, k=k)

        context_parts: List[str] = []
        tables_found: List[str] = []
        for doc in docs:
            context_parts.append(doc.page_content)
            tables_found.append(doc.metadata.get("table_name", "unknown"))

        context_str = "\n\n---\n\n".join(context_parts)
        logger.info(
            "Retrieved %d relevant tables for question: %s",
            len(tables_found),
            tables_found,
        )
        return context_str, tables_found

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    def get_relevant_tables(
        self,
        question: str,
        top_k: Optional[int] = None,
    ) -> List[str]:
        """Return just the table names relevant to a question.
        
        Args:
            question: The user's natural-language question.
            top_k: Number of tables to return.
            
        Returns:
            List of table name strings.
        """
        _, tables = self.retrieve(question, top_k)
        return tables
