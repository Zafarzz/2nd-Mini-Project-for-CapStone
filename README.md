# Flexora — PC Club Booking & Management System

**Course:** System Analysis and Design (IT Business Department)  
**Assessment:** 2nd Mini Project  
**Team Members:**
- **Zafarali Zufaraliyev** — Team Leader (System Architecture, Project Management, Backend & Python–MySQL Integration)
- **Adxam** — Database Designer (ERD, MySQL Schema Design, SQL Queries & Seed Data)
- **Sardor** — UI/UX & Frontend Developer (User Interface Design, Screens & User Flow)
- **Abdulaziz Azizov** — QA & Documentation Specialist (CRUD Testing, Bug Fixing, Report & Presentation)

---

## Project Structure

- `app/` — Full-stack Python 3 + Flask + MySQL 8.0 (`PyMySQL`) web application with parameterized SQL CRUD:
  - `schema.sql` — 5-table 3NF MySQL schema (`flexora_db`) adapted from `schema.dbml`
  - `seed.sql` — Realistic English seed dataset (3 clubs, 7 zones, 14 PCs, 8 customers, 10 bookings)
  - `db.py` & `.env.example` — MySQL connection helper and environment configuration
  - `docker-compose.yml` — One-command MySQL 8.0 container setup
  - `init_db.py` — Database initialization / reset script
  - `app.py` — Flask web application (Dashboard, Clubs & PCs, Customers, Bookings CRUD)
  - `test_crud.py` — Automated end-to-end CRUD test suite against live MySQL
- `screenshots/` — Real application screenshots and generated Entity-Relationship Diagram (`erd.png`)
- `deliverables/` — Course submission files (100% English):
  - `Flexora_Presentation.pptx` — 8-slide PowerPoint presentation
  - `Flexora_Report.docx` — Academic final report (MS Word, 5–6 pages, 12 pt Calibri)
  - `DEMO_SCRIPT.md` — 5-minute defense script and live MySQL walkthrough
- `scripts/` — Reproducible generators for the ERD, screenshots, PowerPoint slides, and Word report

---

## Quick Start (4 Steps)

1. **Start MySQL 8.0 (Docker):**
   ```bash
   cd sad_mini_project/app
   docker compose up -d
   ```
2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run automated CRUD tests against live MySQL:**
   ```bash
   python3 test_crud.py
   ```
4. **Launch the Flexora web application:**
   ```bash
   python3 app.py
   ```
   Then open `http://127.0.0.1:5050` in your browser.
