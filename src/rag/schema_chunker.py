"""
Schema Chunker Module

Converts database schema information into LangChain Document objects
optimized for semantic search and RAG-based retrieval.
"""

import logging
from typing import List

from langchain_core.documents import Document

from src.database.schema_extractor import SchemaInfo, TableInfo

logger = logging.getLogger(__name__)


class SchemaChunker:
    """Converts SchemaInfo into LangChain Document objects for embedding.
    
    Each table is converted into a single Document with a rich natural language
    description optimized for semantic search. Metadata includes table name,
    column names, and database name for structured filtering.
    """

    def chunk_schema(self, schema_info: SchemaInfo) -> List[Document]:
        """Convert full schema into a list of Documents, one per table.
        
        Args:
            schema_info: The extracted database schema information.
            
        Returns:
            List of LangChain Document objects, one per table.
        """
        documents = []
        for table_name in schema_info.get_table_names():
            table_info = schema_info.get_table(table_name)
            if table_info is not None:
                doc = self.chunk_single_table(table_info, schema_info.database_name)
                documents.append(doc)
        
        logger.info(
            "Chunked schema '%s' into %d documents",
            schema_info.database_name,
            len(documents),
        )
        return documents

    def chunk_single_table(self, table_info: TableInfo, database_name: str) -> Document:
        """Create a LangChain Document for a single table.
        
        The page_content is a rich natural language description designed to
        maximise semantic similarity when users ask questions about the data.
        
        Args:
            table_info: Metadata for a single database table.
            database_name: Name of the database the table belongs to.
            
        Returns:
            A LangChain Document with descriptive content and structured metadata.
        """
        content_parts: List[str] = []

        # --- Table header ---
        content_parts.append(
            f"Table: {table_info.name} "
            f"(approximately {table_info.row_count:,} rows)"
        )
        content_parts.append(f"Database: {database_name}")
        content_parts.append("")

        # --- Columns ---
        content_parts.append("Columns:")
        for col in table_info.columns:
            flags: List[str] = []
            if col.is_primary_key:
                flags.append("PRIMARY KEY")
            if col.is_foreign_key:
                flags.append(f"FOREIGN KEY -> {col.foreign_key_ref}")
            if col.is_nullable:
                flags.append("nullable")
            else:
                flags.append("NOT NULL")
            if col.default_value is not None:
                flags.append(f"default={col.default_value}")

            flag_str = ", ".join(flags)
            line = f"  - {col.name} ({col.data_type}) [{flag_str}]"

            if col.sample_values:
                samples = ", ".join(str(v) for v in col.sample_values[:5])
                line += f" | sample values: {samples}"

            content_parts.append(line)

        # --- Primary keys ---
        if table_info.primary_keys:
            content_parts.append("")
            content_parts.append(
                f"Primary key(s): {', '.join(table_info.primary_keys)}"
            )

        # --- Foreign key relationships ---
        if table_info.foreign_keys:
            content_parts.append("")
            content_parts.append("Relationships:")
            for fk_col, fk_ref in table_info.foreign_keys.items():
                content_parts.append(
                    f"  - {table_info.name}.{fk_col} references {fk_ref}"
                )

        # --- Indexes ---
        if table_info.indexes:
            content_parts.append("")
            content_parts.append(f"Indexes: {', '.join(table_info.indexes)}")

        page_content = "\n".join(content_parts)

        metadata = {
            "table_name": table_info.name,
            "column_names": table_info.get_column_names(),
            "database": database_name,
            "row_count": table_info.row_count,
        }

        return Document(page_content=page_content, metadata=metadata)
