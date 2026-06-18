"""
Database Connection Module
--------------------------
Provides a thread-safe singleton database connection manager
using Python's built-in sqlite3 module.
"""

import sqlite3
import threading

from config.db_config import DBConfig


class DatabaseConnection:
    """
    Singleton connection manager for SQLite.

    Usage:
        db = DatabaseConnection()
        result = db.execute_query("SELECT ...", fetch=True)
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_connection(self):
        """Create a new connection (SQLite connections are lightweight)."""
        conn = sqlite3.connect(DBConfig.DATABASE)
        conn.row_factory = sqlite3.Row  # enables dict-like access
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def execute_query(self, query, params=None, fetch=False, commit=False):
        """
        Convenience helper: execute a query and optionally fetch / commit.

        Parameters
        ----------
        query  : str   – SQL statement (may contain ? placeholders)
        params : tuple – Parameter values for placeholders
        fetch  : bool  – If True, return cursor.fetchall() as list[dict]
        commit : bool  – If True, call connection.commit()

        Returns
        -------
        list[dict] when fetch=True, else lastrowid (int).
        """
        # Convert MySQL-style %s placeholders to SQLite ? placeholders
        query = query.replace("%s", "?")

        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params or ())
            if commit:
                conn.commit()
            if fetch:
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            return cursor.lastrowid
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    def execute_transaction(self, callback):
        """
        Execute *callback(conn, cursor)* inside a transaction.

        The caller receives a connection and cursor; the transaction is
        committed on success or rolled back on any exception.
        """
        conn = self._get_connection()
        conn.execute("BEGIN IMMEDIATE")
        cursor = conn.cursor()
        try:
            result = callback(conn, cursor)
            conn.commit()
            return result
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
