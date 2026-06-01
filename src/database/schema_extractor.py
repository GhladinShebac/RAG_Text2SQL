"""
Schema extraction utilities.
Reads MySQL metadata to build rich, structured schema representations
that feed into the RAG context for SQL generation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from loguru import logger

from src.database.connection import DatabaseManager


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class ColumnInfo:
    """Metadata for a single database column."""

    name: str
    data_type: str
    is_nullable: bool = True
    is_primary_key: bool = False
    is_foreign_key: bool = False
    foreign_key_ref: Optional[str] = None
    default_value: Optional[str] = None
    sample_values: List[Any] = field(default_factory=list)


@dataclass
class TableInfo:
    """Metadata for a single database table."""

    name: str
    columns: List[ColumnInfo] = field(default_factory=list)
    row_count: int = 0
    indexes: List[str] = field(default_factory=list)
    primary_keys: List[str] = field(default_factory=list)
    foreign_keys: Dict[str, str] = field(default_factory=dict)

    def get_column_names(self) -> List[str]:
        """Return a list of all column names in this table."""
        return [col.name for col in self.columns]


@dataclass
class SchemaInfo:
    """Metadata for the entire database schema."""

    database_name: str
    tables: Dict[str, TableInfo] = field(default_factory=dict)

    def get_table_names(self) -> List[str]:
        """Return a sorted list of table names."""
        return sorted(self.tables.keys())

    def get_table(self, name: str) -> Optional[TableInfo]:
        """Return a TableInfo by name, or None."""
        return self.tables.get(name)


# ---------------------------------------------------------------------------
# Schema extractor
# ---------------------------------------------------------------------------


class SchemaExtractor:
    """Extracts full schema metadata from a MySQL database."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db = db_manager

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract_full_schema(self) -> SchemaInfo:
        """
        Query the database and return a complete SchemaInfo object
        describing every table, column, key, index, and sample data.
        """
        rows = self.db.execute_query("SHOW TABLES")
        # SHOW TABLES returns dicts with a single key whose name depends on
        # the database – grab the first value from each row.
        table_names: List[str] = [
            list(row.values())[0] for row in rows
        ]

        db_name = self.db._config.get("database", "unknown")
        schema = SchemaInfo(database_name=db_name)

        for table_name in table_names:
            try:
                table_info = self._extract_table_info(table_name)
                schema.tables[table_name] = table_info
            except Exception as exc:
                logger.warning(
                    "Skipping table '{}' due to error: {}", table_name, exc
                )

        logger.info(
            "Extracted schema for '{}': {} tables",
            db_name,
            len(schema.tables),
        )
        return schema

    def generate_schema_text(
        self, schema_info: SchemaInfo
    ) -> Dict[str, str]:
        """
        Generate a natural-language description for each table.

        Returns:
            Dict mapping table name → human-readable description string.
        """
        descriptions: Dict[str, str] = {}

        for table_name, table in schema_info.tables.items():
            lines: List[str] = []
            lines.append(
                f"Table: {table_name} ({table.row_count} rows)"
            )
            lines.append("Columns:")

            for col in table.columns:
                parts = [f"  - {col.name} ({col.data_type})"]
                if col.is_primary_key:
                    parts.append("[PRIMARY KEY]")
                if col.is_foreign_key and col.foreign_key_ref:
                    parts.append(f"[FK -> {col.foreign_key_ref}]")
                if not col.is_nullable:
                    parts.append("[NOT NULL]")
                if col.default_value is not None:
                    parts.append(f"[DEFAULT: {col.default_value}]")
                if col.sample_values:
                    samples_str = ", ".join(str(v) for v in col.sample_values[:5])
                    parts.append(f"[Samples: {samples_str}]")
                lines.append(" ".join(parts))

            if table.primary_keys:
                lines.append(
                    f"Primary Keys: {', '.join(table.primary_keys)}"
                )
            if table.foreign_keys:
                fk_strs = [
                    f"{col} -> {ref}"
                    for col, ref in table.foreign_keys.items()
                ]
                lines.append(f"Foreign Keys: {', '.join(fk_strs)}")
            if table.indexes:
                lines.append(f"Indexes: {', '.join(table.indexes)}")

            descriptions[table_name] = "\n".join(lines)

        return descriptions

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _extract_table_info(self, table_name: str) -> TableInfo:
        """Build a TableInfo for a single table."""
        table = TableInfo(name=table_name)

        # 1. Column metadata via DESCRIBE
        desc_rows = self.db.execute_query(f"DESCRIBE `{table_name}`")
        pk_fields: List[str] = []
        for row in desc_rows:
            is_pk = row.get("Key", "") == "PRI"
            col = ColumnInfo(
                name=row["Field"],
                data_type=row["Type"],
                is_nullable=(row.get("Null", "YES") == "YES"),
                is_primary_key=is_pk,
                default_value=row.get("Default"),
            )
            if is_pk:
                pk_fields.append(col.name)
            table.columns.append(col)
        table.primary_keys = pk_fields

        # 2. Foreign keys from INFORMATION_SCHEMA
        fk_query = (
            "SELECT COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME "
            "FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE "
            "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s "
            "AND REFERENCED_TABLE_NAME IS NOT NULL"
        )
        fk_rows = self.db.execute_query(
            fk_query,
            (self.db._config["database"], table_name),
        )
        for fk in fk_rows:
            col_name = fk["COLUMN_NAME"]
            ref = f"{fk['REFERENCED_TABLE_NAME']}.{fk['REFERENCED_COLUMN_NAME']}"
            table.foreign_keys[col_name] = ref
            # Mark the column as FK
            for col in table.columns:
                if col.name == col_name:
                    col.is_foreign_key = True
                    col.foreign_key_ref = ref

        # 3. Indexes
        idx_rows = self.db.execute_query(f"SHOW INDEX FROM `{table_name}`")
        seen_indexes: set = set()
        for idx in idx_rows:
            key_name = idx.get("Key_name", "")
            if key_name and key_name not in seen_indexes:
                seen_indexes.add(key_name)
                table.indexes.append(key_name)

        # 4. Row count
        count_rows = self.db.execute_query(
            f"SELECT COUNT(*) AS cnt FROM `{table_name}`"
        )
        if count_rows:
            table.row_count = count_rows[0].get("cnt", 0)

        # 5. Sample values (first 3 rows)
        try:
            sample_rows = self.db.execute_query(
                f"SELECT * FROM `{table_name}` LIMIT 3"
            )
            for col in table.columns:
                col.sample_values = [
                    row.get(col.name) for row in sample_rows if col.name in row
                ]
        except Exception:
            pass  # Non-critical – samples are best-effort

        return table
