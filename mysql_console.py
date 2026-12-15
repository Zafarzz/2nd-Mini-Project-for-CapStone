#!/usr/bin/env python3
"""
Flexora — Live MySQL Console & Change Monitor (No Docker Required)

Designed for live demonstrations alongside the web browser:
  - Runs any real SQL query against local MySQL flexora_db (autocommit=True so
    every SELECT immediately sees new rows created/updated/deleted in Flask).
  - Provides 1-key demo shortcuts (bookings, pcs, customers, clubs, counts).
  - Provides `watch` mode to live-monitor database changes every 1.5 seconds.
  - Can also auto-locate and launch the native system `mysql` CLI (`--native`).

Usage:
    python mysql_console.py            # Open interactive MySQL console
    python mysql_console.py --watch    # Start directly in live-refresh monitor mode
    python mysql_console.py --native   # Open native system mysql CLI (XAMPP / MySQL Server)
    python mysql_console.py -e "SQL"   # Execute a single SQL query and exit
"""

import argparse
import glob
import os
import shutil
import subprocess
import sys
import time
from decimal import Decimal

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(ROOT_DIR, "app")
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

SHORTCUTS = {
    "1": (
        "Latest bookings",
        "SELECT booking_code, customer_id, pc_id, duration_hours, total_price, status "
        "FROM bookings ORDER BY booking_id DESC LIMIT 6;",
    ),
    "bookings": (
        "Latest bookings",
        "SELECT booking_code, customer_id, pc_id, duration_hours, total_price, status "
        "FROM bookings ORDER BY booking_id DESC LIMIT 6;",
    ),
    "2": (
        "PC workstations & statuses",
        "SELECT pc_id, club_id, seat_number, hourly_rate, status "
        "FROM pcs ORDER BY club_id ASC, pc_id ASC;",
    ),
    "pcs": (
        "PC workstations & statuses",
        "SELECT pc_id, club_id, seat_number, hourly_rate, status "
        "FROM pcs ORDER BY club_id ASC, pc_id ASC;",
    ),
    "3": (
        "Latest customers",
        "SELECT customer_id, full_name, phone, membership_tier "
        "FROM customers ORDER BY customer_id DESC LIMIT 8;",
    ),
    "customers": (
        "Latest customers",
        "SELECT customer_id, full_name, phone, membership_tier "
        "FROM customers ORDER BY customer_id DESC LIMIT 8;",
    ),
    "4": (
        "Gaming clubs",
        "SELECT club_id, name, city, phone, opens_at, closes_at "
        "FROM clubs ORDER BY club_id ASC;",
    ),
    "clubs": (
        "Gaming clubs",
        "SELECT club_id, name, city, phone, opens_at, closes_at "
        "FROM clubs ORDER BY club_id ASC;",
    ),
    "5": (
        "Row counts across all 5 tables",
        "SELECT "
        "(SELECT COUNT(*) FROM clubs) AS clubs, "
        "(SELECT COUNT(*) FROM zones) AS zones, "
        "(SELECT COUNT(*) FROM pcs) AS pcs, "
        "(SELECT COUNT(*) FROM customers) AS customers, "
        "(SELECT COUNT(*) FROM bookings) AS bookings;",
    ),
    "counts": (
        "Row counts across all 5 tables",
        "SELECT "
        "(SELECT COUNT(*) FROM clubs) AS clubs, "
        "(SELECT COUNT(*) FROM zones) AS zones, "
        "(SELECT COUNT(*) FROM pcs) AS pcs, "
        "(SELECT COUNT(*) FROM customers) AS customers, "
        "(SELECT COUNT(*) FROM bookings) AS bookings;",
    ),
}


def find_mysql_cli() -> str | None:
    """Locate the native `mysql` CLI binary even when not added to Windows PATH."""
    found = shutil.which("mysql")
    if found:
        return found

    candidates = []
    if os.name == "nt":
        candidates.extend([
            r"C:\xampp\mysql\bin\mysql.exe",
            r"D:\xampp\mysql\bin\mysql.exe",
        ])
        for pattern in (
            r"C:\Program Files\MySQL\MySQL Server *\bin\mysql.exe",
            r"C:\Program Files (x86)\MySQL\MySQL Server *\bin\mysql.exe",
            r"C:\Program Files\MariaDB *\bin\mysql.exe",
            r"C:\wamp64\bin\mysql\mysql*\bin\mysql.exe",
            r"C:\laragon\bin\mysql\mysql*\bin\mysql.exe",
        ):
            candidates.extend(sorted(glob.glob(pattern), reverse=True))
    else:
        candidates.extend([
            "/opt/homebrew/bin/mysql",
            "/usr/local/mysql/bin/mysql",
            "/usr/local/bin/mysql",
            "/Applications/XAMPP/xamppfiles/bin/mysql",
            "/Applications/MAMP/Library/bin/mysql",
        ])

    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def launch_native_mysql(cfg: dict) -> int:
    """Launch the native system `mysql` CLI connected directly to flexora_db."""
    mysql_bin = find_mysql_cli()
    if not mysql_bin:
        print("\n[MySQL CLI] Native 'mysql' executable was not found in PATH or standard folders.")
        print("You can still run any SQL query right here in the built-in Flexora MySQL console.")
        return 1

    cmd = [
        mysql_bin,
        f"--host={cfg['host']}",
        f"--port={cfg['port']}",
        f"--user={cfg['user']}",
        cfg["database"],
    ]
    env = os.environ.copy()
    if cfg.get("password"):
        env["MYSQL_PWD"] = cfg["password"]

    print(f"[MySQL CLI] Launching: {mysql_bin} ({cfg['user']}@{cfg['host']}:{cfg['port']}/{cfg['database']})")
    print("Type 'exit' to return.\n")
    return subprocess.call(cmd, env=env)


def format_cell(value) -> tuple[str, bool]:
    """Return (formatted_text, is_numeric) matching official MySQL CLI formatting."""
    if value is None:
        return "NULL", False
    if isinstance(value, bool):
        return ("1" if value else "0"), True
    if isinstance(value, (int, float, Decimal)):
        return str(value), True
    return str(value), False


def print_mysql_table(columns: list[str], rows: list[tuple], elapsed: float) -> None:
    """Render query results as a classic MySQL ASCII border table."""
    if not rows:
        print(f"Empty set ({elapsed:.2f} sec)")
        return

    formatted_rows = []
    col_numeric = [True] * len(columns)
    widths = [len(col) for col in columns]

    for row in rows:
        f_row = []
        for idx, val in enumerate(row):
            text, is_num = format_cell(val)
            if val is not None and not is_num:
                col_numeric[idx] = False
            if len(text) > widths[idx]:
                widths[idx] = len(text)
            f_row.append(text)
        formatted_rows.append(f_row)

    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    header = "| " + " | ".join(col.ljust(widths[i]) for i, col in enumerate(columns)) + " |"

    print(border)
    print(header)
    print(border)
    for f_row in formatted_rows:
        cells = []
        for i, text in enumerate(f_row):
            cells.append(text.rjust(widths[i]) if col_numeric[i] else text.ljust(widths[i]))
        print("| " + " | ".join(cells) + " |")
    print(border)
    noun = "row" if len(rows) == 1 else "rows"
    print(f"{len(rows)} {noun} in set ({elapsed:.2f} sec)")


def open_console_connection(cfg: dict):
    """
    Open a PyMySQL connection with autocommit=True so every SELECT sees
    committed changes from the web app immediately (no stale REPEATABLE READ snapshot).
    """
    import pymysql

    return pymysql.connect(
        host=cfg["host"],
        port=int(cfg["port"]),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset="utf8mb4",
        autocommit=True,
    )


def ensure_alive(conn, cfg: dict):
    """Return an active MySQL connection, reconnecting cleanly if the server dropped it."""
    import pymysql

    try:
        conn.ping(reconnect=False)
        return conn
    except (pymysql.Error, OSError):
        try:
            conn.close()
        except Exception:
            pass
        return open_console_connection(cfg)


def execute_sql(conn, cfg: dict, sql: str):
    """Execute one or more semicolon-separated SQL statements and print MySQL-style output."""
    import pymysql

    statements = [s.strip() for s in sql.split(";") if s.strip()]
    for stmt in statements:
        start = time.perf_counter()
        try:
            conn = ensure_alive(conn, cfg)
            with conn.cursor() as cursor:
                affected = cursor.execute(stmt)
                elapsed = time.perf_counter() - start
                if cursor.description:
                    columns = [col[0] for col in cursor.description]
                    rows = list(cursor.fetchall())
                    print_mysql_table(columns, rows, elapsed)
                else:
                    noun = "row" if affected == 1 else "rows"
                    print(f"Query OK, {affected} {noun} affected ({elapsed:.2f} sec)")
        except pymysql.Error as exc:
            err_code = exc.args[0] if exc.args else ""
            err_msg = exc.args[1] if len(exc.args) > 1 else str(exc)
            print(f"ERROR {err_code}: {err_msg}")
    return conn


def clear_screen() -> None:
    """Clear terminal screen cleanly on Windows, macOS, and Linux."""
    os.system("cls" if os.name == "nt" else "clear")


def watch_live_changes(conn, cfg: dict, interval: float = 1.5):
    """
    Continuously poll MySQL and display live bookings, PC statuses, and recent changes.
    Ideal for keeping open next to the browser during a live presentation.
    """
    prev_bookings: dict[str, tuple] | None = None
    prev_pcs: dict[str, str] | None = None
    change_log: list[str] = []

    try:
        while True:
            conn = ensure_alive(conn, cfg)
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        (SELECT COUNT(*) FROM clubs)     AS clubs,
                        (SELECT COUNT(*) FROM zones)     AS zones,
                        (SELECT COUNT(*) FROM pcs)       AS pcs,
                        (SELECT COUNT(*) FROM customers) AS customers,
                        (SELECT COUNT(*) FROM bookings)  AS bookings
                    """
                )
                counts = cursor.fetchone()

                cursor.execute(
                    """
                    SELECT b.booking_code, cu.full_name, p.seat_number,
                           b.duration_hours, b.total_price, b.status
                    FROM bookings b
                    JOIN customers cu ON cu.customer_id = b.customer_id
                    JOIN pcs p ON p.pc_id = b.pc_id
                    ORDER BY b.booking_id DESC
                    LIMIT 6
                    """
                )
                booking_cols = [c[0] for c in cursor.description]
                booking_rows = list(cursor.fetchall())

                cursor.execute(
                    """
                    SELECT CONCAT(c.name, ' / ', p.seat_number) AS seat,
                           p.hourly_rate, p.status
                    FROM pcs p
                    JOIN clubs c ON c.club_id = p.club_id
                    ORDER BY p.club_id ASC, p.pc_id ASC
                    """
                )
                pc_rows = list(cursor.fetchall())

            now_str = time.strftime("%H:%M:%S")
            curr_bookings = {r[0]: r for r in booking_rows}
            curr_pcs = {r[0]: r[2] for r in pc_rows}

            if prev_bookings is not None:
                for code, row in curr_bookings.items():
                    if code not in prev_bookings:
                        change_log.insert(0, f"[{now_str}] INSERT booking {code} ({row[1]}, {row[2]}, ${row[4]}, {row[5]})")
                    elif prev_bookings[code] != row:
                        change_log.insert(0, f"[{now_str}] UPDATE booking {code}: {prev_bookings[code][5]} -> {row[5]}")
                for code in prev_bookings:
                    if code not in curr_bookings:
                        change_log.insert(0, f"[{now_str}] DELETE booking {code}")

            if prev_pcs is not None:
                for seat, status in curr_pcs.items():
                    if seat in prev_pcs and prev_pcs[seat] != status:
                        change_log.insert(0, f"[{now_str}] PC STATUS {seat}: {prev_pcs[seat]} -> {status}")

            prev_bookings = curr_bookings
            prev_pcs = curr_pcs
            change_log = change_log[:6]

            clear_screen()
            print("=" * 78)
            print(f"  FLEXORA LIVE MYSQL MONITOR  |  {cfg['database']}@{cfg['host']}:{cfg['port']}  |  {now_str}")
            print("  (Press Ctrl+C to return to SQL prompt)")
            print("=" * 78)
            print(
                f"  Counts: clubs={counts[0]}  zones={counts[1]}  pcs={counts[2]}  "
                f"customers={counts[3]}  bookings={counts[4]}"
            )
            print("-" * 78)
            print("  LATEST BOOKINGS (SELECT ... FROM bookings ORDER BY booking_id DESC LIMIT 6)")
            print_mysql_table(booking_cols, booking_rows, 0.0)

            occupied = [f"{r[0]}" for r in pc_rows if r[2] == "Occupied"]
            maint = [f"{r[0]}" for r in pc_rows if r[2] == "Maintenance"]
            avail_cnt = sum(1 for r in pc_rows if r[2] == "Available")
            print(f"\n  PCs: {avail_cnt} Available | {len(occupied)} Occupied | {len(maint)} Maintenance")
            if occupied:
                print("  Occupied seats: " + ", ".join(occupied))

            print("\n  RECENT LIVE CHANGES DETECTED IN MYSQL:")
            if change_log:
                for entry in change_log:
                    print(f"    * {entry}")
            else:
                print("    (Waiting for changes from http://127.0.0.1:5050 ...)")

            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nExited live monitor.\n")
    return conn


def print_help() -> None:
    """Print available interactive console commands and shortcuts."""
    print(
        "\nQuick shortcuts (or type any real MySQL SQL query):\n"
        "  1  / bookings   - Latest 6 bookings\n"
        "  2  / pcs        - All PC seats and live statuses\n"
        "  3  / customers  - Latest customers\n"
        "  4  / clubs      - Gaming clubs\n"
        "  5  / counts     - Row counts across all 5 tables\n"
        "  watch           - Live auto-refreshing monitor (updates every 1.5s)\n"
        "  native          - Open native system `mysql` CLI (if installed)\n"
        "  clear           - Clear screen\n"
        "  help            - Show this help\n"
        "  exit / quit     - Exit console\n"
    )


def interactive_shell(conn, cfg: dict):
    """Run an interactive MySQL console loop."""
    with conn.cursor() as cursor:
        cursor.execute("SELECT VERSION()")
        server_version = cursor.fetchone()[0]

    print("=" * 68)
    print("  Flexora — Live MySQL Console")
    print("=" * 68)
    print(f"  Server   : MySQL / MariaDB {server_version}")
    print(f"  Connected: {cfg['user']}@{cfg['host']}:{cfg['port']} / {cfg['database']}")
    print_help()

    buffer: list[str] = []
    while True:
        prompt = f"mysql [{cfg['database']}]> " if not buffer else "    -> "
        try:
            line = input(prompt)
        except KeyboardInterrupt:
            print("^C")
            buffer.clear()
            continue
        except EOFError:
            print("\nBye")
            break

        stripped = line.strip()
        if not buffer and not stripped:
            continue

        lower = stripped.lower().rstrip(";")
        if not buffer:
            if lower in ("exit", "quit", "\\q"):
                print("Bye")
                break
            if lower in ("help", "\\h", "?"):
                print_help()
                continue
            if lower in ("clear", "cls"):
                clear_screen()
                continue
            if lower == "watch":
                conn = watch_live_changes(conn, cfg)
                continue
            if lower == "native":
                launch_native_mysql(cfg)
                continue
            if lower in SHORTCUTS:
                label, sql = SHORTCUTS[lower]
                print(f"-- {label}\n{sql}")
                conn = execute_sql(conn, cfg, sql)
                print()
                continue

        buffer.append(line)
        joined = "\n".join(buffer).strip()

        # Execute immediately if statement ends with ';' OR is a single-line complete SQL query
        first_word = joined.split()[0].upper() if joined.split() else ""
        is_single_line_sql = (
            len(buffer) == 1
            and first_word in ("SELECT", "SHOW", "DESCRIBE", "DESC", "EXPLAIN", "USE")
        )
        if joined.endswith(";") or is_single_line_sql:
            conn = execute_sql(conn, cfg, joined)
            print()
            buffer.clear()
    return conn


def main() -> None:
    parser = argparse.ArgumentParser(description="Flexora Live MySQL Console")
    parser.add_argument("--watch", action="store_true", help="Start directly in live-refresh monitor mode")
    parser.add_argument("--native", action="store_true", help="Launch native system mysql CLI instead")
    parser.add_argument("-e", "--execute", type=str, default=None, help="Execute a single SQL query and exit")
    args = parser.parse_args()

    from run import ensure_dependencies, ensure_mysql_connection
    import init_db

    ensure_dependencies()
    cfg = ensure_mysql_connection()
    init_db.ensure_database_initialized()

    if args.native:
        raise SystemExit(launch_native_mysql(cfg))

    conn = open_console_connection(cfg)
    try:
        if args.execute:
            conn = execute_sql(conn, cfg, args.execute)
        elif args.watch:
            conn = watch_live_changes(conn, cfg)
        else:
            conn = interactive_shell(conn, cfg)
    finally:
        try:
            conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
