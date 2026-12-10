"""
Flexora — Database Initializer
Executes schema.sql and seed.sql against the configured MySQL server.
Useful for resetting demo data before a presentation or setting up a local MySQL instance.
"""

import os
import pymysql
from db import get_db_config

APP_DIR = os.path.dirname(os.path.abspath(__file__))


def run_sql_file(cursor, filepath: str) -> None:
    """Read and execute semicolon-delimited SQL statements from a file."""
    with open(filepath, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Strip single-line SQL comments and split into statements
    lines = [
        line for line in sql_content.splitlines()
        if not line.strip().startswith("--")
    ]
    cleaned = "\n".join(lines)
    statements = [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]
    for stmt in statements:
        cursor.execute(stmt)


def initialize_database() -> None:
    """Create schema and load English seed data into flexora_db."""
    cfg = get_db_config()
    database_name = cfg.pop("database")
    conn = pymysql.connect(**cfg)
    try:
        with conn.cursor() as cursor:
            run_sql_file(cursor, os.path.join(APP_DIR, "schema.sql"))
            run_sql_file(cursor, os.path.join(APP_DIR, "seed.sql"))
        conn.commit()
        print(f"Successfully initialized database '{database_name}' with schema.sql and seed.sql.")
    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
