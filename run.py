#!/usr/bin/env python3
"""
Flexora — One-Command Local Launcher (No Docker Required)

Usage:
    python run.py              # Auto-install deps, connect to local MySQL, init DB, open browser
    python run.py --reset-db   # Reset flexora_db to fresh seed data before launching
    python run.py --test       # Run automated CRUD test suite against local MySQL
    python run.py --no-browser # Start server without auto-opening a browser tab
"""

import argparse
import getpass
import importlib
import os
import socket
import subprocess
import sys
import threading
import webbrowser

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(ROOT_DIR, "app")
REQ_FILE = os.path.join(APP_DIR, "requirements.txt")

REQUIRED_MODULES = [
    ("flask", "Flask"),
    ("pymysql", "PyMySQL"),
    ("dotenv", "python-dotenv"),
    ("cryptography", "cryptography"),
]


def ensure_dependencies() -> None:
    """Install required Python packages automatically if any are missing."""
    missing = []
    for mod_name, pkg_name in REQUIRED_MODULES:
        try:
            importlib.import_module(mod_name)
        except ImportError:
            missing.append(pkg_name)

    if not missing:
        return

    print(f"[Setup] Installing missing dependencies: {', '.join(missing)}...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", REQ_FILE],
            cwd=ROOT_DIR,
        )
    except subprocess.CalledProcessError as exc:
        print(f"\n[Error] Failed to install dependencies from {REQ_FILE}.")
        print("Try running manually:")
        print(f"    {sys.executable} -m pip install -r app/requirements.txt")
        raise SystemExit(exc.returncode)


def test_mysql_connection(host: str, port: int, user: str, password: str) -> None:
    """Attempt to connect to the local MySQL server (without requiring flexora_db yet)."""
    import pymysql

    conn = pymysql.connect(
        host=host,
        port=int(port),
        user=user,
        password=password,
        charset="utf8mb4",
        connect_timeout=5,
    )
    conn.close()


def prompt_mysql_credentials(current_cfg: dict) -> tuple[str, int, str, str]:
    """Interactively prompt for local MySQL credentials with defaults."""
    print("\nEnter your local MySQL connection details (press Enter to keep default):")
    host = input(f"  MySQL Host [{current_cfg['host']}]: ").strip() or current_cfg["host"]

    while True:
        port_raw = input(f"  MySQL Port [{current_cfg['port']}]: ").strip()
        if not port_raw:
            port = int(current_cfg["port"])
            break
        if port_raw.isdigit() and 1 <= int(port_raw) <= 65535:
            port = int(port_raw)
            break
        print("  Please enter a valid port number (e.g., 3306).")

    user = input(f"  MySQL User [{current_cfg['user']}]: ").strip() or current_cfg["user"]
    password = getpass.getpass("  MySQL Password (leave empty for XAMPP / no password): ")
    return host, port, user, password


def ensure_mysql_connection() -> dict:
    """
    Verify connectivity to local MySQL.
    If defaults fail, guide the user interactively and save working credentials to app/.env.
    """
    import pymysql
    import db

    db.reload_env()
    cfg = db.get_db_config()
    host = cfg["host"]
    port = int(cfg["port"])
    user = cfg["user"]
    password = cfg["password"]
    database = cfg["database"]

    while True:
        try:
            test_mysql_connection(host, port, user, password)
            return {
                "host": host,
                "port": port,
                "user": user,
                "password": password,
                "database": database,
            }
        except pymysql.Error as exc:
            err_code = exc.args[0] if exc.args else None
            err_msg = exc.args[1] if len(exc.args) > 1 else str(exc)

            print(f"\n[MySQL] Could not connect to {user}@{host}:{port} -> {err_msg}")

            if not sys.stdin.isatty():
                print("Configure app/.env (copy from app/.env.example) with your local MySQL credentials.")
                raise SystemExit(1)

            if err_code == 2003:
                print("\nMySQL server does not appear to be running.")
                print("  - XAMPP: open XAMPP Control Panel and click 'Start' next to MySQL.")
                print("  - Windows MySQL Service: open Services -> start 'MySQL80' (or 'MySQL').")
                print("  - macOS (Homebrew): run 'brew services start mysql'.")
                print("  - Linux: run 'sudo systemctl start mysql' (or 'mariadb').")
                choice = input("\nPress [Enter] to retry, 'c' to change settings, or 'q' to quit: ").strip().lower()
                if choice == "q":
                    raise SystemExit(1)
                if choice != "c":
                    continue
            else:
                print("Tip: On XAMPP the password is usually empty; on MySQL Installer it is the root password you chose.")

            try:
                host, port, user, password = prompt_mysql_credentials(
                    {"host": host, "port": port, "user": user, "password": password}
                )
            except (KeyboardInterrupt, EOFError):
                print("\nCancelled.")
                raise SystemExit(1)

            try:
                test_mysql_connection(host, port, user, password)
            except pymysql.Error as retry_exc:
                retry_msg = retry_exc.args[1] if len(retry_exc.args) > 1 else str(retry_exc)
                print(f"[MySQL] Still unable to connect: {retry_msg}")
                again = input("Try again? [Y/n]: ").strip().lower()
                if again == "n":
                    raise SystemExit(1)
                continue

            db.save_db_env(host=host, port=port, user=user, password=password, database=database)
            print(f"[MySQL] Connected! Saved settings to {os.path.relpath(db.ENV_FILE, ROOT_DIR)}.")
            return {
                "host": host,
                "port": port,
                "user": user,
                "password": password,
                "database": database,
            }


def pick_available_port(host: str, preferred_port: int) -> int:
    """Return preferred_port if available, otherwise find the next free port."""
    for candidate in range(preferred_port, preferred_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind((host, candidate))
                return candidate
            except OSError:
                continue
    return preferred_port


def run_tests() -> int:
    """Run the automated CRUD test suite against the configured local MySQL database."""
    import unittest

    suite = unittest.defaultTestLoader.discover(APP_DIR, pattern="test_crud.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Flexora PC Club Booking System — Local Launcher")
    parser.add_argument("--reset-db", action="store_true", help="Drop and recreate flexora_db with fresh seed data")
    parser.add_argument("--test", action="store_true", help="Run automated CRUD test suite and exit")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open the browser")
    args = parser.parse_args()

    print("=" * 60)
    print("  Flexora — PC Club Booking & Management System")
    print("=" * 60)

    ensure_dependencies()

    if APP_DIR not in sys.path:
        sys.path.insert(0, APP_DIR)

    conn_info = ensure_mysql_connection()
    print(f"[MySQL] Connected to {conn_info['user']}@{conn_info['host']}:{conn_info['port']}")

    import init_db

    if args.reset_db:
        print("[Database] Resetting flexora_db with fresh seed data...")
        init_db.initialize_database()
    else:
        created = init_db.ensure_database_initialized()
        if created:
            print("[Database] Created 'flexora_db' and loaded seed data (3 clubs, 7 zones, 14 PCs, 8 customers, 10 bookings).")
        else:
            print("[Database] 'flexora_db' is ready.")

    if args.test:
        print("\n[Tests] Running automated CRUD tests against live MySQL...")
        raise SystemExit(run_tests())

    from app import app as flask_app

    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    preferred_port = int(os.environ.get("FLASK_PORT", "5050"))
    port = pick_available_port(host, preferred_port)
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    url = f"http://{host}:{port}"

    print("-" * 60)
    print(f"  App URL : {url}")
    print(f"  Database: {conn_info['database']} ({conn_info['host']}:{conn_info['port']})")
    print("  Press Ctrl+C to stop the server.")
    print("-" * 60)

    if not args.no_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()

    try:
        flask_app.run(host=host, port=port, debug=debug, use_reloader=False)
    except KeyboardInterrupt:
        print("\nFlexora server stopped.")


if __name__ == "__main__":
    main()
