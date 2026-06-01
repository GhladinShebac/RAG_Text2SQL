"""
SQL Generator
LangChain-based SQL generation using retrieved schema context and conversational memory.
"""

import re
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from src.llm.provider import get_llm

SQL_SYSTEM_PROMPT = """You are an expert MySQL database analyst. Given the database schema context and a natural language question, generate ONLY the SQL query.

Rules:
1. Output ONLY the SQL query, nothing else. No explanations, no markdown.
2. Use only tables and columns that exist in the provided schema.
3. Use proper MySQL syntax.
4. For ambiguous questions, make reasonable assumptions.
5. Always use explicit column names instead of SELECT *.
6. Add reasonable LIMIT clauses for large result sets.
7. Use JOINs when the question involves multiple related tables.

Database Schema:
{schema_context}
"""


class SQLGenerator:
    """Generates SQL queries from natural language using an LLM chain."""

    def __init__(self):
        self.llm = get_llm()
        self.prompt = ChatPromptTemplate.from_messages([
            ('system', SQL_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name='chat_history', optional=True),
            ('human', '{question}')
        ])
        self.chain = self.prompt | self.llm | StrOutputParser()

    def generate(self, question: str, schema_context: str, chat_history: list = None) -> str:
        """Generate SQL from natural language question.

        Args:
            question: The user's natural language question.
            schema_context: Formatted database schema information.
            chat_history: Optional list of LangChain messages for conversational context.

        Returns:
            Cleaned SQL query string.
        """
        inputs = {
            'question': question,
            'schema_context': schema_context,
            'chat_history': chat_history or []
        }
        raw_sql = self.chain.invoke(inputs)
        return self._clean_sql(raw_sql)

    def _clean_sql(self, raw: str) -> str:
        """Remove markdown code fences and clean up SQL.

        Args:
            raw: Raw LLM output that may contain markdown formatting.

        Returns:
            Clean SQL string without fences or trailing semicolons.
        """
        sql = raw.strip()
        # Remove ```sql ... ``` or ``` ... ```
        sql = re.sub(r'^```(?:sql)?\s*', '', sql)
        sql = re.sub(r'\s*```$', '', sql)
        sql = sql.strip()
        # Remove trailing semicolons for safety
        sql = sql.rstrip(';')
        return sql
