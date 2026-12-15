# Flexora — 5-Minute Presentation & Live Demonstration Script

**Course:** System Analysis and Design (IT Business Department)  
**Assessment:** 2nd Mini Project  
**Project Title:** Flexora — PC Club Booking & Management System  
**Target Duration:** Exactly 5 Minutes (3:00 Slides + 1:30 Live Demo + 0:30 Wrap-Up)

---

## Team Roles & Speaking Assignments

| Team Member | Role | Assigned Segment |
| --- | --- | --- |
| **Zafarali Zufaraliyev** | Team Leader (System Architecture, Backend & Python–MySQL) | Slides 1–2, Slide 6, Live Demo |
| **Adxam** | Database Designer (ERD, MySQL Schema, SQL & Seed Data) | Slide 4 & MySQL CLI Verification |
| **Sardor** | UI/UX & Frontend Developer (UI Design, Screens & Flow) | Slides 3 & 5 |
| **Abdulaziz Azizov** | QA & Documentation Specialist (CRUD Testing, Report & Slides) | Slides 7 & 8 |

---

## Part 1: Slide-by-Slide Presentation Plan (0:00 – 3:00)

### Slide 1 — Title & Team Introduction (0:00 – 0:20 | Zafarali Zufaraliyev)
> "Good morning/afternoon everyone. We are presenting **Flexora**, a PC Club Booking and Management System developed for our System Analysis and Design 2nd Mini Project. Our team consists of Zafarali Zufaraliyev as Team Leader and Backend Developer, Adxam as Database Designer, Sardor as UI/UX and Frontend Developer, and Abdulaziz Azizov as QA and Documentation Specialist."

### Slide 2 — Project Purpose & Objectives (0:20 – 0:50 | Zafarali Zufaraliyev)
> "Gaming clubs frequently manage PC reservations manually through spreadsheets or phone calls, leading to double bookings, slow check-ins, and inconsistent pricing. Flexora solves this by providing a centralized Python and MySQL web application that manages multiple clubs, tracks seat hardware and hourly tariffs, prevents overlapping bookings, and calculates real-time occupancy and revenue directly from the database."

### Slide 3 — Main Features & CRUD Overview (0:50 – 1:20 | Sardor)
> "The system is organized around four operational modules with full CRUD support:
> 1. **Operations Dashboard** displaying live MySQL KPIs—total clubs, available PCs, active bookings, and revenue.
> 2. **Clubs & PC Workstations** to create, inspect, update hardware specs, hourly rates, and seat status, or remove unused entries.
> 3. **Customers** to manage player profiles and membership tiers.
> 4. **Bookings** to create seat reservations with automatic price calculation, filter by status, complete or cancel sessions, and delete records."

### Slide 4 — Relational Database Design & ERD (1:20 – 2:00 | Adxam)
> "Our MySQL 8.0 database, `flexora_db`, is normalized to Third Normal Form across five tables adapted from the Flexora production schema: `clubs`, `zones`, `pcs`, `customers`, and `bookings`.  
> Each club contains one or more tariff zones (`Standard`, `VIP`, `Bootcamp`), and each zone contains individual PC seats. The core `bookings` table links a customer, a club, and a PC with foreign keys (`ON DELETE RESTRICT`) to protect historical integrity, while snapshotting `hourly_rate_snapshot` and enforcing `CHECK` constraints such as `end_time > start_time`."

### Slide 5 — User Interface & Application Screens (2:00 – 2:25 | Sardor)
> "The web interface follows Flexora's Flat Blue design language—Deep Navy navigation, Cloud White workspace, Flexora Blue primary actions, and monospace tabular numerals for pricing and seat IDs. Here you can see real screenshots of the live Dashboard, Clubs & PCs inventory, the Create Booking form with live price preview, and the searchable Bookings list."

### Slide 6 — Python–MySQL Implementation (2:25 – 2:55 | Zafarali Zufaraliyev)
> "On the backend, we intentionally use Flask with `PyMySQL` and pure parameterized SQL queries rather than a heavy ORM. Every write operation uses `%s` placeholders to prevent SQL injection, wraps multi-step updates in transactions, and synchronizes seat status automatically when a booking is created, completed, or cancelled."

### Slide 7 — Live Demonstration Preview (2:55 – 3:05 | Abdulaziz Azizov)
> "Next, we will demonstrate the live application end-to-end: creating a new booking in the browser, verifying the newly inserted row directly inside MySQL, updating its status to Completed, and deleting the test record."

---

## Part 2: Step-by-Step Live Demonstration Walkthrough (3:05 – 4:35)

### Pre-Demo Checklist (Run 2 minutes before presenting)
1. Make sure local MySQL is running (e.g., **XAMPP Control Panel → Start MySQL** or Windows MySQL service).
2. Launch Flexora with one click:
   - **Windows:** Double-click `start.bat`
   - **macOS / Linux:** Run `./start.sh` or `python3 run.py`
   *(To reset demo data cleanly before starting, run `python run.py --reset-db`.)*
3. Open two windows side-by-side:
   - **Browser:** `http://127.0.0.1:5050` (opens automatically)
   - **MySQL Console:** double-click `mysql_console.bat` (Windows) or run `./mysql_console.sh` (macOS/Linux)
     - Type any SQL query directly (`SELECT ...`), press `1` (bookings) / `2` (PCs) / `5` (counts), type `watch` for live auto-refreshing changes, or type `native` to open the native `mysql` CLI directly in `flexora_db`.

### Live Demo Steps (90 Seconds)

1. **Step 1 — Dashboard Overview (15 sec | Zafarali)**
   - Show `http://127.0.0.1:5050/`.
   - Point out live MySQL KPI cards: **3 Total Clubs**, **9 / 14 Available PCs**, **4 Active Bookings**, and **Total Revenue ($137.10)**.

2. **Step 2 — CREATE a Booking in the Browser (25 sec | Zafarali)**
   - Click **+ New Booking** (`/bookings/new`).
   - Select Customer: **Sophia Lin (Gold)**.
   - Select Club: **Flexora Central Arena**, PC Seat: **PRO-01 (Bootcamp — $8.00/hr)**.
   - Select Duration: **3.0 hours** → point out the live summary automatically calculating **$24.00**.
   - Enter Note: `"Live Defense Demo"` and click **Confirm Reservation & Save to MySQL**.
   - Show the green confirmation banner (`Booking FLX-1011 confirmed`) and the new row at the top of `/bookings`.

3. **Step 3 — READ & VERIFY Directly in MySQL Terminal (20 sec | Adxam)**
   - Switch to the terminal and run:
     ```sql
     SELECT booking_code, customer_id, pc_id, duration_hours, total_price, status
     FROM bookings
     ORDER BY booking_id DESC
     LIMIT 3;
     ```
   - Point out that `FLX-1011` (`$24.00`, `Active`) is persisted in MySQL `flexora_db`.
   - Also verify seat status updated automatically:
     ```sql
     SELECT seat_number, status FROM pcs WHERE seat_number = 'PRO-01';
     ```
     *(Shows `Occupied`.)*

4. **Step 4 — UPDATE & DELETE Lifecycle (30 sec | Abdulaziz)**
   - Back in the browser on `/bookings`, filter by **Active** or search `FLX-1011`.
   - Click **Complete** on `FLX-1011` → badge changes from `Active` to `Completed`, and `PRO-01` automatically returns to `Available`.
   - Click **Delete** on `FLX-1011` and confirm → row disappears.
   - Run `SELECT COUNT(*) FROM bookings;` in MySQL terminal to confirm the deletion persisted immediately.

---

## Part 3: Conclusion & Q&A Handoff (4:35 – 5:00 | Abdulaziz Azizov)

### Slide 8 — Conclusion & Future Improvements
> "In summary, Flexora fulfills all System Analysis and Design requirements: a normalized 5-table MySQL schema, a responsive Flask web application with full parameterized CRUD, automated conflict prevention, and 100% passing automated tests (`test_crud.py`).  
> Looking ahead, future enhancements include interactive floor-plan seat maps, online wallet and payment gateway integration, automated email/SMS reminders, and role-based authentication for multi-branch club staff. Thank you for listening—we are happy to answer any questions!"
