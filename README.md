# Flexora — PC Club Booking & Management System

**Course:** System Analysis and Design (IT Business Department)  
**Assessment:** 2nd Mini Project  
**Team Members:**
- **Zafarali Zufaraliyev** — Team Leader (System Architecture, Project Management, Backend & Python–MySQL Integration)
- **Adxam** — Database Designer (ERD, MySQL Schema Design, SQL Queries & Seed Data)
- **Sardor** — UI/UX & Frontend Developer (User Interface Design, Screens & User Flow)
- **Abdulaziz Azizov** — QA & Documentation Specialist (CRUD Testing, Bug Fixing, Report & Presentation)

---

## Quick Start (No Docker Required)

**Prerequisites:** Python 3.10+ and a running local MySQL server (e.g., **XAMPP**, **MySQL Server**, **MySQL Workbench**, or **MariaDB**).

1. **Start your local MySQL server** (for example, click **Start** next to MySQL in XAMPP Control Panel).
2. **Launch Flexora (one click):**
   - **Windows:** Double-click `start.bat`
   - **macOS / Linux:** Run `./start.sh` (or `python3 run.py`)

What happens automatically:
- Creates a virtual environment and installs Python dependencies (`app/requirements.txt`).
- Connects to local MySQL (`127.0.0.1:3306`, user `root`, empty password by default). If your MySQL uses a password or different port, the launcher prompts for it once and saves it to `app/.env`.
- Automatically creates the `flexora_db` database, 5 normalized tables (`schema.sql`), and realistic seed data (`seed.sql`) on first run.
- Opens `http://127.0.0.1:5050` in your browser.

### Showing Live Changes in MySQL Console (For Defense Demo)

Open a second window side-by-side with the browser:
- **Windows:** Double-click `mysql_console.bat`
- **macOS / Linux:** Run `./mysql_console.sh` (or `python3 mysql_console.py`)

Inside the console (`mysql [flexora_db]>`):
- Run **any real SQL query** (e.g., `SELECT * FROM bookings;`, `SHOW TABLES;`) — changes made in the browser appear immediately.
- Use **1-key demo shortcuts**: `1` (latest bookings), `2` (PC statuses), `3` (customers), `4` (clubs), `5` (row counts).
- Type **`watch`** for a **live auto-refreshing monitor** (updates every 1.5s and logs every `INSERT` / `UPDATE` / `DELETE` as you click in the browser).
- Type **`native`** (or run `mysql_console.bat --native`) to open the system `mysql` CLI directly in `flexora_db` (automatically finds XAMPP / MySQL Server even if not in `PATH`).

### Useful Commands

```bash
# Run automated end-to-end CRUD tests against live MySQL
python run.py --test

# Reset flexora_db back to clean demo seed data before presenting
python run.py --reset-db
```

---

## Project Structure

- `start.bat` / `start.sh` / `run.py` — One-click cross-platform local launchers (auto-setup + browser auto-open)
- `mysql_console.bat` / `mysql_console.sh` / `mysql_console.py` — One-click MySQL console & live change monitor (`watch` mode + native `mysql` CLI auto-finder)
- `app/` — Full-stack Python 3 + Flask + MySQL (`PyMySQL`) web application with parameterized SQL CRUD:
  - `schema.sql` — 5-table 3NF MySQL schema (`flexora_db`) adapted from `schema.dbml`
  - `seed.sql` — Realistic English seed dataset (3 clubs, 7 zones, 14 PCs, 8 customers, 10 bookings)
  - `db.py` & `.env.example` — Local MySQL connection helper and environment configuration
  - `init_db.py` — Database auto-initialization / reset script
  - `app.py` — Flask web application (Dashboard, Clubs & PCs, Customers, Bookings CRUD)
  - `test_crud.py` — Automated end-to-end CRUD test suite against live MySQL
- `screenshots/` — Real application screenshots and generated Entity-Relationship Diagram (`erd.png`)
- `deliverables/` — Course submission files (100% English):
  - `Flexora_Presentation.pptx` — 8-slide PowerPoint presentation
  - `Flexora_Report.docx` — Academic final report (MS Word, 5–6 pages, 12 pt Calibri)
  - `DEMO_SCRIPT.md` — 5-minute defense script and live MySQL walkthrough
- `scripts/` — Reproducible generators for the ERD, screenshots, PowerPoint slides, and Word report
