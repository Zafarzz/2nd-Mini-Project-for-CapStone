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

# Load environment variables from app/.env if present
ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(ENV_FILE)


def reload_env() -> None:
    """Reload environment variables from app/.env (overriding previous values)."""
    load_dotenv(ENV_FILE, override=True)


def _format_env_value(value: str) -> str:
    """Format a value safely for a .env file."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"' if any(c in value for c in (' ', '#', '"', "'", '$')) else value


def save_db_env(host: str, port: int, user: str, password: str, database: str = "flexora_db") -> None:
    """Persist MySQL connection settings to app/.env and update current process env."""
    content = (
        "# Flexora Local MySQL Connection Configuration (auto-generated)\n"
        f"MYSQL_HOST={_format_env_value(host)}\n"
        f"MYSQL_PORT={int(port)}\n"
        f"MYSQL_USER={_format_env_value(user)}\n"
        f"MYSQL_PASSWORD={_format_env_value(password)}\n"
        f"MYSQL_DATABASE={_format_env_value(database)}\n"
        "\n"
        "# Flask Application Settings\n"
        f"FLASK_HOST={os.environ.get('FLASK_HOST', '127.0.0.1')}\n"
        f"FLASK_PORT={os.environ.get('FLASK_PORT', '5050')}\n"
        f"FLASK_DEBUG={os.environ.get('FLASK_DEBUG', '0')}\n"
        f"SECRET_KEY={os.environ.get('SECRET_KEY', 'flexora-sad-mini-project-secret-key')}\n"
    )
    with open(ENV_FILE, "w", encoding="utf-8") as f:
        f.write(content)

    os.environ["MYSQL_HOST"] = host
    os.environ["MYSQL_PORT"] = str(port)
    os.environ["MYSQL_USER"] = user
    os.environ["MYSQL_PASSWORD"] = password
    os.environ["MYSQL_DATABASE"] = database


def get_db_config() -> dict:
    """Return local MySQL connection settings from environment variables with defaults."""
    return {
        "host": os.environ.get("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.environ.get("MYSQL_PORT", "3306")),
        "user": os.environ.get("MYSQL_USER", "root"),
        "password": os.environ.get("MYSQL_PASSWORD", ""),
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
