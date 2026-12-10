"""
Flexora — MySQL Database Connection Helper
Uses PyMySQL with parameterized SQL queries (no ORM) so every CRUD operation
directly demonstrates the Python-to-MySQL relational database workflow.
"""

import os
from contextlib import contextmanager
from dotenv import load_dotenv
import pymysql
from pymysql.cursors import DictCursor

# Load environment variables from .env if present
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


def get_db_config() -> dict:
    """Return MySQL connection settings from environment variables with defaults."""
    return {
        "host": os.environ.get("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.environ.get("MYSQL_PORT", "3307")),
        "user": os.environ.get("MYSQL_USER", "flexora_user"),
        "password": os.environ.get("MYSQL_PASSWORD", "flexora_pass"),
        "database": os.environ.get("MYSQL_DATABASE", "flexora_db"),
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": False,
    }


def get_connection(include_database: bool = True) -> pymysql.connections.Connection:
    """Create and return a new PyMySQL database connection."""
    cfg = get_db_config()
    if not include_database:
        cfg.pop("database", None)
    return pymysql.connect(**cfg)


@contextmanager
def db_cursor(commit: bool = False):
    """Context manager yielding a MySQL DictCursor with automatic commit/rollback."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            yield cursor
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple = ()) -> list[dict]:
    """Execute a parameterized SELECT query and return all matching rows."""
    with db_cursor(commit=False) as cursor:
        cursor.execute(sql, params)
        return list(cursor.fetchall())


def fetch_one(sql: str, params: tuple = ()) -> dict | None:
    """Execute a parameterized SELECT query and return a single row or None."""
    with db_cursor(commit=False) as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()


def execute_write(sql: str, params: tuple = ()) -> tuple[int, int]:
    """
    Execute a parameterized INSERT, UPDATE, or DELETE statement.
    Returns (rowcount, lastrowid).
    """
    with db_cursor(commit=True) as cursor:
        rowcount = cursor.execute(sql, params)
        return rowcount, cursor.lastrowid
