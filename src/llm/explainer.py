"""
Query Explainer
Provides SQL-to-English explanations and natural language result summarization.
"""

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.llm.provider import get_llm
import pandas as pd


class QueryExplainer:
    """Explains SQL queries and summarizes their results in natural language."""

    def __init__(self):
        self.llm = get_llm(temperature=0.3)

    def explain_sql(self, sql: str) -> str:
        """Convert SQL to English explanation.

        Args:
            sql: The SQL query to explain.

        Returns:
            A concise English explanation of what the query does.
        """
        prompt = ChatPromptTemplate.from_messages([
            ('system', 'You are a helpful assistant. Explain the following SQL query in simple, clear English. Keep it concise (2-3 sentences max).'),
            ('human', 'Explain this SQL query:\n{sql}')
        ])
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({'sql': sql})

    def summarize_results(self, question: str, sql: str, df: pd.DataFrame) -> str:
        """Generate a natural language summary of query results.

        Args:
            question: The original natural language question.
            sql: The SQL query that was executed.
            df: The pandas DataFrame containing query results.

        Returns:
            A concise summary of the results, or a fallback message on error.
        """
        # Create a compact data preview
        if df.empty:
            return 'The query returned no results.'

        preview = df.head(5).to_string(index=False)
        row_count = len(df)
        col_info = ', '.join(df.columns.tolist())

        prompt = ChatPromptTemplate.from_messages([
            ('system', 'You are a data analyst. Summarize the query results in 2-3 sentences. Be specific about numbers and findings. Do not repeat the SQL.'),
            ('human', 'Question: {question}\nSQL: {sql}\nTotal rows: {row_count}\nColumns: {col_info}\nData preview:\n{preview}')
        ])
        chain = prompt | self.llm | StrOutputParser()
        try:
            return chain.invoke({
                'question': question,
                'sql': sql,
                'row_count': str(row_count),
                'col_info': col_info,
                'preview': preview
            })
        except Exception as e:
            return f'Retrieved {row_count} rows with columns: {col_info}.'
