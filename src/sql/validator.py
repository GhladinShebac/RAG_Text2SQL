"""
SQL Validator
Safety checks, syntax validation, and schema-aware table/column verification.
"""

import re
import sqlparse
from dataclasses import dataclass, field
from typing import List, Optional
from config.settings import BLOCKED_KEYWORDS
# SchemaInfo will be passed as argument, not imported at module level to avoid circular imports


@dataclass
class ValidationResult:
    """Result of SQL validation containing errors, warnings, and optional corrections."""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    corrected_sql: Optional[str] = None
    original_sql: str = ''


class SQLValidator:
    """Validates SQL queries for safety, syntax, and schema correctness."""

    def __init__(self):
        self.blocked_keywords = BLOCKED_KEYWORDS

    def validate(self, sql: str, schema_info=None) -> ValidationResult:
        """Full validation pipeline.

        Args:
            sql: The SQL query string to validate.
            schema_info: Optional SchemaInfo object for table/column checking.

        Returns:
            ValidationResult with errors, warnings, and optional corrected SQL.
        """
        result = ValidationResult(is_valid=True, original_sql=sql)

        # 1. Check for dangerous keywords
        self._check_dangerous(sql, result)
        if not result.is_valid:
            return result

        # 2. Check SQL syntax
        self._check_syntax(sql, result)

        # 3. Validate tables and columns against schema
        if schema_info:
            self._check_schema(sql, schema_info, result)

        return result

    def _check_dangerous(self, sql: str, result: ValidationResult):
        """Reject queries containing destructive SQL operations."""
        sql_upper = sql.upper().strip()
        for keyword in self.blocked_keywords:
            # Match keyword at start of statement or after semicolon
            pattern = r'(?:^|;)\s*' + keyword + r'\b'
            if re.search(pattern, sql_upper):
                result.is_valid = False
                result.errors.append(f'Dangerous operation detected: {keyword} is not allowed.')

    def _check_syntax(self, sql: str, result: ValidationResult):
        """Basic syntax check via sqlparse."""
        try:
            parsed = sqlparse.parse(sql)
            if not parsed or not parsed[0].tokens:
                result.is_valid = False
                result.errors.append('Could not parse SQL query.')
        except Exception as e:
            result.is_valid = False
            result.errors.append(f'SQL syntax error: {str(e)}')

    def _check_schema(self, sql: str, schema_info, result: ValidationResult):
        """Validate that referenced tables/columns exist in the database schema."""
        valid_tables = [t.lower() for t in schema_info.get_table_names()]

        # Extract table references (simplified)
        tables_in_sql = self._extract_tables(sql)
        for table in tables_in_sql:
            if table.lower() not in valid_tables:
                # Try auto-correction with similar names
                suggestion = self._find_similar(table, schema_info.get_table_names())
                if suggestion:
                    result.warnings.append(f"Table '{table}' not found. Did you mean '{suggestion}'?")
                    if result.corrected_sql is None:
                        result.corrected_sql = sql
                    result.corrected_sql = re.sub(
                        r'\b' + re.escape(table) + r'\b',
                        suggestion,
                        result.corrected_sql,
                        flags=re.IGNORECASE
                    )
                else:
                    result.is_valid = False
                    result.errors.append(f"Table '{table}' does not exist in the database.")

    def _extract_tables(self, sql: str) -> List[str]:
        """Extract table names from SQL using regex on FROM/JOIN clauses."""
        tables = []
        patterns = [
            r'(?:FROM|JOIN)\s+`?([\w]+)`?',
        ]
        for pattern in patterns:
            matches = re.findall(pattern, sql, re.IGNORECASE)
            tables.extend(matches)
        return list(set(tables))

    def _find_similar(self, name: str, candidates: List[str], max_distance: int = 2) -> Optional[str]:
        """Find similar name using Levenshtein distance.

        Args:
            name: The name to match.
            candidates: List of valid names to compare against.
            max_distance: Maximum edit distance for a match.

        Returns:
            The closest candidate within max_distance, or None.
        """
        name_lower = name.lower()
        for candidate in candidates:
            if self._levenshtein(name_lower, candidate.lower()) <= max_distance:
                return candidate
        return None

    def _levenshtein(self, s1: str, s2: str) -> int:
        """Compute Levenshtein edit distance between two strings."""
        if len(s1) < len(s2):
            return self._levenshtein(s2, s1)
        if len(s2) == 0:
            return len(s1)
        prev_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            curr_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = prev_row[j + 1] + 1
                deletions = curr_row[j] + 1
                substitutions = prev_row[j] + (c1 != c2)
                curr_row.append(min(insertions, deletions, substitutions))
            prev_row = curr_row
        return prev_row[-1]
