"""
Pipeline Orchestrator — the central brain of the AI Data Assistant.

Chains together: RAG retrieval → SQL generation → validation → optimization →
execution → explanation, returning a rich AgentResponse dataclass.
"""

import pandas as pd
import json
import os
import time
import datetime
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from loguru import logger

from config.settings import LOG_FILE, MAX_RESULT_ROWS
from src.database.connection import DatabaseManager
from src.database.schema_extractor import SchemaExtractor, SchemaInfo
from src.rag.retriever import SchemaRetriever
from src.llm.sql_generator import SQLGenerator
from src.llm.explainer import QueryExplainer
from src.sql.validator import SQLValidator
from src.sql.optimizer import SQLOptimizer


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class AgentResponse:
    """Immutable result object returned by QueryAgent.process_question()."""

    success: bool
    question: str
    sql: str = ""
    optimized_sql: str = ""
    dataframe: Optional[pd.DataFrame] = None
    explanation: str = ""
    result_summary: str = ""
    tables_used: List[str] = field(default_factory=list)
    validation_warnings: List[str] = field(default_factory=list)
    optimization_suggestions: List[str] = field(default_factory=list)
    error: str = ""
    execution_time_ms: float = 0


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

class QueryAgent:
    """
    Orchestrates the full question-to-answer pipeline.

    Lifecycle
    ---------
    1. Construct with a connected ``DatabaseManager``.
    2. Call ``initialize()`` once to extract the schema and build the FAISS
       index.
    3. Call ``process_question()`` for every user question.
    """

    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db = db_manager
        self.schema_extractor = SchemaExtractor(db_manager)
        self.retriever = SchemaRetriever()
        self.sql_generator = SQLGenerator()
        self.explainer = QueryExplainer()
        self.validator = SQLValidator()
        self.optimizer = SQLOptimizer()
        self._schema_info: Optional[SchemaInfo] = None

    # ------------------------------------------------------------------
    # Initialization
    # ------------------------------------------------------------------

    def initialize(self) -> SchemaInfo:
        """Extract the database schema and build / refresh the FAISS index."""
        logger.info("Initializing QueryAgent — extracting schema …")
        self._schema_info = self.schema_extractor.extract_full_schema()
        self.retriever.index_schema(self._schema_info)
        logger.info(
            f"Schema indexed: {len(self._schema_info.get_table_names())} tables"
        )
        return self._schema_info

    @property
    def schema_info(self) -> Optional[SchemaInfo]:
        """Currently loaded schema (``None`` before ``initialize()``)."""
        return self._schema_info

    # ------------------------------------------------------------------
    # Main pipeline
    # ------------------------------------------------------------------

    def process_question(
        self,
        question: str,
        chat_history: list = None,
    ) -> AgentResponse:
        """
        Full pipeline:
        question → retrieve schema → generate SQL → validate → optimize →
        execute → explain → return AgentResponse.
        """
        start = time.time()

        try:
            # 1. Retrieve relevant schema context via RAG
            logger.info(f"Processing question: {question!r}")
            schema_context, tables_used = self.retriever.retrieve(question)

            # 2. Generate SQL from the LLM
            raw_sql = self.sql_generator.generate(
                question, schema_context, chat_history
            )
            logger.debug(f"Generated SQL: {raw_sql}")

            # 3. Validate SQL
            validation = self.validator.validate(raw_sql, self._schema_info)
            if not validation.is_valid:
                return AgentResponse(
                    success=False,
                    question=question,
                    sql=raw_sql,
                    error="\n".join(validation.errors),
                    validation_warnings=validation.warnings,
                    tables_used=tables_used,
                    execution_time_ms=(time.time() - start) * 1000,
                )

            # Use corrected SQL if the validator provided one
            sql_after_validation = validation.corrected_sql or raw_sql

            # 4. Optimize SQL
            optimization = self.optimizer.optimize(
                sql_after_validation, self._schema_info
            )
            final_sql = optimization.optimized_sql or sql_after_validation

            # 5. Execute the query
            logger.info("Executing SQL …")
            df = pd.read_sql(final_sql, self.db.get_raw_connection())
            if len(df) > MAX_RESULT_ROWS:
                df = df.head(MAX_RESULT_ROWS)
                logger.warning(
                    f"Result truncated to {MAX_RESULT_ROWS} rows"
                )

            # 6. Explain and summarize
            explanation = self._safe_explain(final_sql)
            result_summary = self._safe_summarize(question, final_sql, df)

            elapsed_ms = (time.time() - start) * 1000

            # 7. Log this query
            self._log_query(question, raw_sql, final_sql, len(df), elapsed_ms)

            return AgentResponse(
                success=True,
                question=question,
                sql=raw_sql,
                optimized_sql=final_sql,
                dataframe=df,
                explanation=explanation,
                result_summary=result_summary,
                tables_used=tables_used,
                validation_warnings=validation.warnings,
                optimization_suggestions=optimization.suggestions,
                execution_time_ms=elapsed_ms,
            )

        except Exception as exc:
            logger.error(f"Agent error: {exc}")
            return AgentResponse(
                success=False,
                question=question,
                error=str(exc),
                execution_time_ms=(time.time() - start) * 1000,
            )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _safe_explain(self, sql: str) -> str:
        """Generate an explanation, swallowing any LLM errors."""
        try:
            return self.explainer.explain_sql(sql)
        except Exception as exc:
            logger.warning(f"Explanation failed: {exc}")
            return ""

    def _safe_summarize(
        self, question: str, sql: str, df: pd.DataFrame
    ) -> str:
        """Generate a result summary, falling back to a row-count message."""
        try:
            return self.explainer.summarize_results(question, sql, df)
        except Exception as exc:
            logger.warning(f"Summarization failed: {exc}")
            return f"Query returned {len(df)} row{'s' if len(df) != 1 else ''}."

    def _log_query(
        self,
        question: str,
        raw_sql: str,
        final_sql: str,
        row_count: int,
        elapsed_ms: float,
    ) -> None:
        """Append a JSONL log entry for analytics / auditing."""
        try:
            os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
            log_entry = {
                "timestamp": datetime.datetime.now().isoformat(),
                "question": question,
                "raw_sql": raw_sql,
                "final_sql": final_sql,
                "row_count": row_count,
                "execution_time_ms": round(elapsed_ms, 2),
            }
            with open(LOG_FILE, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(log_entry) + "\n")
        except Exception as exc:
            logger.warning(f"Failed to write query log: {exc}")
