"""
Database connection manager using PyMySQL.
Provides connection pooling, auto-reconnect, and safe query execution.
"""

from typing import Any, Dict, List, Optional

import pymysql
import pymysql.cursors
from loguru import logger


class DatabaseManager:
    """Manages a single PyMySQL connection with auto-reconnect."""

    def __init__(
        self,
        host: str,
        user: str,
        password: str,
        database: str,
        port: int = 3306,
    ) -> None:
        self._config: Dict[str, Any] = {
            "host": host,
            "user": user,
            "password": password,
            "database": database,
            "port": port,
            "charset": "utf8mb4",
            "cursorclass": pymysql.cursors.DictCursor,
        }
        self._connection: Optional[pymysql.connections.Connection] = None

    # ------------------------------------------------------------------
    # Connection lifecycle
    # ------------------------------------------------------------------

    def connect(self) -> pymysql.connections.Connection:
        """Create a fresh connection and return it."""
        try:
            self._connection = pymysql.connect(**self._config)
            logger.info(
                "Connected to MySQL {}@{}:{}/{}",
                self._config["user"],
                self._config["host"],
                self._config["port"],
                self._config["database"],
            )
            return self._connection
        except pymysql.MySQLError as exc:
            logger.error("Failed to connect to MySQL: {}", exc)
            raise

    @property
    def connection(self) -> pymysql.connections.Connection:
        """
        Return the current connection, reconnecting automatically if
        the connection has been lost.
        """
        if self._connection is None:
            return self.connect()
        try:
            self._connection.ping(reconnect=True)
        except pymysql.MySQLError:
            logger.warning("Connection lost – reconnecting…")
            return self.connect()
        return self._connection

    # ------------------------------------------------------------------
    # Query execution
    # ------------------------------------------------------------------

    def execute_query(
        self,
        query: str,
        params: Optional[tuple] = None,
    ) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return all rows as a list of dicts.

        Args:
            query: SQL query string (may contain %s placeholders).
            params: Optional tuple of parameters for the query.

        Returns:
            List of row dictionaries.
        """
        conn = self.connection
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                results: List[Dict[str, Any]] = cursor.fetchall()
            conn.commit()
            return results
        except pymysql.MySQLError as exc:
            logger.error("Query execution failed: {}\nQuery: {}", exc, query)
            raise

    # ------------------------------------------------------------------
    # Raw connection access (for pandas read_sql, etc.)
    # ------------------------------------------------------------------

    def get_raw_connection(self) -> pymysql.connections.Connection:
        """
        Return the underlying PyMySQL connection object.
        Useful for pandas ``read_sql`` which needs a DB-API connection.
        """
        return self.connection

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def is_connected(self) -> bool:
        """Return True if the connection is alive."""
        if self._connection is None:
            return False
        try:
            self._connection.ping(reconnect=False)
            return True
        except pymysql.MySQLError:
            return False

    def close(self) -> None:
        """Close the connection if it is open."""
        if self._connection is not None:
            try:
                self._connection.close()
                logger.info("MySQL connection closed.")
            except pymysql.MySQLError:
                pass
            finally:
                self._connection = None
