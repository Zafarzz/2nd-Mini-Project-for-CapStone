"""
Flexora — Real Application Screenshot Capture Script
Starts the Flask app against live MySQL 8.0 and captures high-resolution
screenshots of every key screen using Playwright Chromium.
"""

import os
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BASE_DIR, "app")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
BASE_URL = "http://127.0.0.1:5050"


def wait_for_server(url: str, timeout: int = 20) -> None:
    """Poll the Flask health endpoint until it responds 200 OK."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError(f"Flask server did not respond at {url} within {timeout}s")


def main():
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)

    # Reset seed data so screenshots always show clean initial state
    subprocess.run([sys.executable, os.path.join(APP_DIR, "init_db.py")], check=True, cwd=APP_DIR)

    # Start Flask app subprocess
    server = subprocess.Popen(
        [sys.executable, os.path.join(APP_DIR, "app.py")],
        cwd=APP_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    try:
        wait_for_server(f"{BASE_URL}/api/health")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)

            targets = [
                ("/", "01_dashboard.png"),
                ("/clubs", "02_clubs_pcs.png"),
                ("/bookings/new", "03_create_booking.png"),
                ("/bookings", "04_bookings_list.png"),
                ("/customers", "05_customers.png"),
            ]

            for route, filename in targets:
                page.goto(f"{BASE_URL}{route}", wait_until="networkidle")
                page.wait_for_timeout(250)
                out_file = os.path.join(SCREENSHOT_DIR, filename)
                page.screenshot(path=out_file, full_page=False)
                print(f"Captured {route} -> {out_file}")

            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    main()
