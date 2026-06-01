"""
SQL Optimizer
Applies automatic improvements: SELECT * expansion, LIMIT injection,
WHERE-clause warnings, index suggestions, and SQL formatting.
"""

import re
import sqlparse
from dataclasses import dataclass, field
from typing import List, Optional
from config.settings import DEFAULT_LIMIT


@dataclass
class OptimizationResult:
    """Result of SQL optimization with suggestions and warnings."""
    original_sql: str
    optimized_sql: str
    suggestions: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class SQLOptimizer:
    """Optimizes SQL queries for safety, performance, and readability."""

    def __init__(self):
        self.default_limit = DEFAULT_LIMIT

    def optimize(self, sql: str, schema_info=None) -> OptimizationResult:
        """Run the full optimization pipeline.

        Args:
            sql: The SQL query to optimize.
            schema_info: Optional SchemaInfo for column expansion and index hints.

        Returns:
            OptimizationResult with the optimized SQL and any suggestions/warnings.
        """
        result = OptimizationResult(original_sql=sql, optimized_sql=sql)

        # 1. Replace SELECT * with explicit columns
        if schema_info:
            result.optimized_sql = self._replace_select_star(result.optimized_sql, schema_info)
            if result.optimized_sql != sql:
                result.suggestions.append('Replaced SELECT * with explicit column names.')

        # 2. Add LIMIT if missing
        if self._needs_limit(result.optimized_sql):
            result.optimized_sql = self._add_limit(result.optimized_sql)
            result.suggestions.append(f'Added LIMIT {self.default_limit} to prevent large result sets.')

        # 3. Check for missing WHERE (warn only)
        if self._missing_where_warning(result.optimized_sql):
            result.warnings.append('Query has no WHERE clause — this may return many rows.')

        # 4. Index suggestions
        if schema_info:
            idx_suggestions = self._suggest_indexes(result.optimized_sql, schema_info)
            result.suggestions.extend(idx_suggestions)

        # 5. Format SQL nicely
        result.optimized_sql = sqlparse.format(
            result.optimized_sql,
            reindent=True,
            keyword_case='upper'
        ).strip()

        return result

    def _replace_select_star(self, sql: str, schema_info) -> str:
        """Replace SELECT * with explicit columns when the target table is known."""
        pattern = r'SELECT\s+\*\s+FROM\s+`?([\w]+)`?'
        match = re.search(pattern, sql, re.IGNORECASE)
        if match:
            table_name = match.group(1)
            table = schema_info.get_table(table_name)
            if table:
                columns = ', '.join(f'`{c}`' for c in table.get_column_names())
                sql = re.sub(
                    r'SELECT\s+\*',
                    f'SELECT {columns}',
                    sql,
                    count=1,
                    flags=re.IGNORECASE
                )
        return sql

    def _needs_limit(self, sql: str) -> bool:
        """Determine if the query would benefit from a LIMIT clause."""
        sql_upper = sql.upper()
        # Don't add LIMIT to aggregate queries or subqueries
        if any(kw in sql_upper for kw in ['COUNT(', 'SUM(', 'AVG(', 'MIN(', 'MAX(', 'GROUP BY']):
            return False
        if 'LIMIT' in sql_upper:
            return False
        return True

    def _add_limit(self, sql: str) -> str:
        """Append a default LIMIT clause to the query."""
        sql = sql.rstrip().rstrip(';')
        return f'{sql} LIMIT {self.default_limit}'

    def _missing_where_warning(self, sql: str) -> bool:
        """Check if a SELECT query is missing a WHERE clause (non-aggregate)."""
        sql_upper = sql.upper()
        if 'WHERE' not in sql_upper and 'SELECT' in sql_upper:
            # Don't warn for aggregate-only queries
            if not any(kw in sql_upper for kw in ['COUNT(', 'SUM(', 'AVG(']):
                return True
        return False

    def _suggest_indexes(self, sql: str, schema_info) -> List[str]:
        """Suggest indexes for columns used in WHERE clauses that lack them."""
        suggestions = []
        # Find WHERE column conditions
        where_cols = re.findall(r'WHERE\s+`?([\w]+)`?\s*[=<>]', sql, re.IGNORECASE)
        for col in where_cols:
            # Check if this column is indexed in any table
            for table_name, table in schema_info.tables.items():
                for c in table.columns:
                    if c.name.lower() == col.lower():
                        if not c.is_primary_key and f'idx_{col}' not in [i.lower() for i in table.indexes]:
                            suggestions.append(f'Consider adding an index on {table_name}.{col} for faster filtering.')
        return suggestions
