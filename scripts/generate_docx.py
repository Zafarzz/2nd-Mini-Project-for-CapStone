"""
Flexora — Academic Final Report Generator (MS Word .docx, 5-6 Pages)
Generates deliverables/Flexora_Report.docx in 12pt Calibri with Flexora styling,
numbered sections, relational schema table, code excerpts, ERD, live screenshots,
CRUD test cases, and team contributions.
"""

import os
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS = os.path.join(BASE_DIR, "screenshots")
OUT_DOCX = os.path.join(BASE_DIR, "deliverables", "Flexora_Report.docx")

# Flexora Academic Palette
HEX_NAVY = "0B1F3A"
HEX_BLUE = "1F6FEB"
HEX_CLOUD = "F4F7FB"
HEX_BORDER = "D3DFEE"
HEX_GREEN_BG = "DCFCE7"

RGB_NAVY = RGBColor(0x0B, 0x1F, 0x3A)
RGB_BLUE = RGBColor(0x1F, 0x6F, 0xEB)
RGB_TEXT = RGBColor(0x1E, 0x29, 0x3B)
RGB_MUTED = RGBColor(0x4B, 0x61, 0x7E)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_GREEN = RGBColor(0x15, 0x80, 0x3D)


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color_hex=HEX_BORDER):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Flexora — PC Club Booking & Management System   |   Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = RGB_MUTED

    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def add_heading_num(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    # Bottom accent border under section heading
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="{HEX_BLUE}"/></w:pBdr>'
    )
    pPr.append(pBdr)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(13.5)
    run.font.bold = True
    run.font.color.rgb = RGB_NAVY
    return p


def add_body(doc, text: str, space_after=3.5, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.07
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.font.name = "Calibri"
        r0.font.size = Pt(12)
        r0.font.bold = True
        r0.font.color.rgb = RGB_NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(12)
    r.font.color.rgb = RGB_TEXT
    return p


def add_bullet(doc, lead: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.06
    r1 = p.add_run(f"{lead}: ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(12)
    r1.font.bold = True
    r1.font.color.rgb = RGB_NAVY
    r2 = p.add_run(text)
    r2.font.name = "Calibri"
    r2.font.size = Pt(12)
    r2.font.color.rgb = RGB_TEXT
    return p


def add_code_block(doc, title: str, code_text: str):
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, HEX_NAVY)

    # Header bar
    c0 = tbl.cell(0, 0)
    set_cell_shading(c0, HEX_NAVY)
    set_cell_margins(c0, top=35, bottom=35, left=100, right=100)
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)
    r0 = p0.add_run(title)
    r0.font.name = "Consolas"
    r0.font.size = Pt(9)
    r0.font.bold = True
    r0.font.color.rgb = RGB_WHITE

    # Code body
    c1 = tbl.cell(1, 0)
    set_cell_shading(c1, HEX_CLOUD)
    set_cell_margins(c1, top=48, bottom=48, left=100, right=100)
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.line_spacing = 1.02
    r1 = p1.add_run(code_text)
    r1.font.name = "Consolas"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGB_NAVY

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)


def add_styled_table(doc, headers: list[str], rows: list[list[str]], col_widths=None, font_size=9.5):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, HEX_BORDER)

    # Header row
    hdr_cells = tbl.rows[0].cells
    for idx, text in enumerate(headers):
        cell = hdr_cells[idx]
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=42, bottom=42, left=70, right=70)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGB_WHITE

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row_cells = tbl.rows[r_idx + 1].cells
        bg = HEX_CLOUD if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row_cells[c_idx]
            if val == "PASS":
                set_cell_shading(cell, HEX_GREEN_BG)
            else:
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=34, bottom=34, left=70, right=70)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.03
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            if c_idx == 0 or val == "PASS":
                r.font.bold = True
            r.font.color.rgb = RGB_GREEN if val == "PASS" else RGB_TEXT

    if col_widths:
        for row in tbl.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    return tbl


def add_figure(doc, image_path: str, caption: str, width_in=5.75):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(2)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(image_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(4)
    r = p_cap.add_run(caption)
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.italic = True
    r.font.color.rgb = RGB_MUTED


def build_report():
    doc = Document()

    # Standard compact academic margins for clean 6-page layout
    for sec in doc.sections:
        sec.top_margin = Inches(0.55)
        sec.bottom_margin = Inches(0.55)
        sec.left_margin = Inches(0.68)
        sec.right_margin = Inches(0.68)
        add_page_number_footer(sec)

    # Set default Normal style to Calibri 12pt
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGB_TEXT

    # =========================================================================
    # TITLE HEADER BANNER (Academic Cover Block — Page 1 Top)
    # =========================================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = banner.cell(0, 0)
    set_cell_shading(cell, HEX_NAVY)
    set_cell_margins(cell, top=160, bottom=160, left=180, right=180)

    p_dept = cell.paragraphs[0]
    p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dept.paragraph_format.space_after = Pt(4)
    r_dept = p_dept.add_run("IT BUSINESS DEPARTMENT  ·  SYSTEM ANALYSIS AND DESIGN  ·  2ND MINI PROJECT")
    r_dept.font.name = "Calibri"
    r_dept.font.size = Pt(10)
    r_dept.font.bold = True
    r_dept.font.color.rgb = RGBColor(0x38, 0xBD, 0xF8)

    p_title = cell.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run("Flexora — PC Club Booking & Management System")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = RGB_WHITE

    p_sub = cell.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(8)
    r_sub = p_sub.add_run("Final Project Report: Relational Database Design & Full-Stack CRUD Implementation (Python + MySQL)")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(11.5)
    r_sub.font.color.rgb = RGBColor(0xDC, 0xEA, 0xFF)

    p_team = cell.add_paragraph()
    p_team.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_team.paragraph_format.space_after = Pt(0)
    r_team = p_team.add_run("Team Members: Zafarali Zufaraliyev (Team Leader)  |  Adxam  |  Sardor  |  Abdulaziz Azizov")
    r_team.font.name = "Calibri"
    r_team.font.size = Pt(10.5)
    r_team.font.bold = True
    r_team.font.color.rgb = RGB_WHITE

    # =========================================================================
    # 1. INTRODUCTION AND PROJECT OBJECTIVES
    # =========================================================================
    add_heading_num(doc, "1. Introduction and Project Objectives")
    add_body(
        doc,
        "Modern esports arenas and PC gaming clubs operate dozens of high-performance workstations across multiple pricing tiers such as Standard Arena, VIP Lounge, and Pro Bootcamp halls. When reservations, seat availability, and hourly billing are managed manually through spreadsheets or phone calls, club staff frequently encounter double bookings, revenue leakage, and inconsistent tracking of hardware maintenance.",
    )
    add_body(
        doc,
        "Flexora (PC Club Booking & Management System) was designed and implemented to replace manual processes with a reliable, relational database-backed web application. Built using Python 3, Flask, and MySQL 8.0, Flexora enables administrators to manage multiple gaming venues, configure workstation hardware specifications and hourly tariffs, register customers, and process conflict-free seat reservations with real-time financial reporting.",
    )
    add_body(doc, "The primary objectives of this 2nd Mini Project are:", space_after=3)
    add_bullet(doc, "Relational Database Modeling", "Adapt the production Flexora PostgreSQL schema (schema.dbml) into a clean, Third Normal Form (3NF) MySQL 8.0 database (flexora_db) with strict primary key, foreign key, uniqueness, and CHECK constraints.")
    add_bullet(doc, "Direct Python–MySQL Integration", "Implement full Create, Read, Update, and Delete (CRUD) workflows using PyMySQL and pure parameterized SQL statements without heavy ORM abstraction.")
    add_bullet(doc, "Operational Automation", "Automatically calculate total session cost, snapshot hourly rates at booking time, block overlapping active reservations, and synchronize PC seat status.")
    add_bullet(doc, "Quality Assurance", "Verify every CRUD route and business rule against a live Dockerized MySQL 8.0 database using an automated Python unittest suite.")

    # =========================================================================
    # 2. SYSTEM OVERVIEW AND MAIN FUNCTIONS
    # =========================================================================
    add_heading_num(doc, "2. System Overview and Main Functions")
    add_body(
        doc,
        "Flexora follows a clean three-tier web architecture consisting of a responsive HTML/CSS/JavaScript presentation tier styled in Flexora's Flat Blue brand identity, a Flask application controller executing domain validation and SQL transactions, and a MySQL 8.0 relational database tier persisting all operational records. The system provides four core functional modules:",
    )
    add_bullet(doc, "Operations Dashboard (Read & Analytics)", "Queries real-time aggregate metrics directly from MySQL: total active clubs, available versus total PC seats, active and completed bookings, and total club revenue. Also renders a per-club occupancy breakdown and a feed of recent reservations.")
    add_bullet(doc, "Clubs & PC Workstations (Full CRUD)", "Allows operators to create, edit, and delete gaming venues as well as individual PC seats. Operators can update seat hardware specifications (GPU, CPU, RAM, monitor refresh rate), hourly tariff rates, and operational status (Available, Occupied, Maintenance), and filter workstations by club or status.")
    add_bullet(doc, "Customer Directory (Full CRUD)", "Manages player accounts identified by unique phone numbers and optional email addresses, segmented by membership tier (Regular, Silver, Gold, VIP). Displays each customer's lifetime booking count and total spending using SQL LEFT JOIN aggregations.")
    add_bullet(doc, "Booking Reservations (Core CRUD Module)", "Provides a dedicated Create Booking screen with dynamic club-to-PC filtering and live client-side/server-side total price calculation. The Bookings List supports keyword search, status filter pills (All, Active, Completed, Cancelled), one-click lifecycle transitions that automatically release seats, and permanent record deletion.")

    # =========================================================================
    # 3. SYSTEM DESIGN AND DATABASE DESIGN
    # =========================================================================
    add_heading_num(doc, "3. System Design and Database Design")
    add_body(
        doc,
        "The database schema in flexora_db was adapted from the 10-table production Flexora specification (schema.dbml) by focusing on the five core operational entities required for club and reservation management: clubs, zones, pcs, customers, and bookings. Authentication infrastructure tables (otp_codes, refresh_tokens, user_identities) and notifications were excluded to keep the relational design streamlined, normalized to 3NF, and transparent during live SQL verification.",
    )

    add_figure(
        doc,
        os.path.join(SCREENSHOTS, "erd.png"),
        "Figure 1: Entity-Relationship Diagram (ERD) of flexora_db (MySQL 8.0, InnoDB Engine, 5 Tables, 6 Foreign Keys).",
        width_in=5.75,
    )

    add_body(
        doc,
        "Table 1 summarizes every entity, its primary and foreign keys, key attributes, and referential integrity rules defined in app/schema.sql:",
        space_after=4,
    )

    schema_rows = [
        ["clubs", "PK: club_id\nUQ: (name, city)", "name, city, address, phone, opens_at, closes_at, is_active, created_at", "Stores multi-branch gaming club venues and operating hours. Parent of zones, pcs, and bookings."],
        ["zones", "PK: zone_id\nFK: club_id -> clubs\nUQ: (club_id, name)", "name, zone_type (Standard/VIP/Bootcamp), price_per_hour, gpu, cpu, ram_gb, monitor_hz", "Defines pricing halls and base hardware specs inside a club. ON DELETE CASCADE from clubs; CHECK price > 0."],
        ["pcs", "PK: pc_id\nFK: club_id -> clubs\nFK: zone_id -> zones", "seat_number (UQ per club), specs, hourly_rate, status (Available/Occupied/Maintenance)", "Individual gaming workstations. Supports direct spec, tariff, and operational status updates. CHECK hourly_rate > 0."],
        ["customers", "PK: customer_id\nUQ: phone, email", "full_name, phone, email, membership_tier (Regular/Silver/Gold/VIP), is_active", "Registered players using phone-first identity adapted from Flexora users table."],
        ["bookings", "PK: booking_id\nUQ: booking_code\nFK: customer_id, club_id, pc_id", "start_time, end_time, duration_hours, hourly_rate_snapshot, total_price, status, notes", "Core reservation table. ON DELETE RESTRICT preserves history. CHECK end_time > start_time and total_price >= 0."],
    ]
    add_styled_table(
        doc,
        ["Table", "Keys & Constraints", "Key Columns", "Role & Referential Rules"],
        schema_rows,
        col_widths=[0.95, 1.55, 2.25, 2.25],
        font_size=9.5,
    )

    # =========================================================================
    # 4. IMPLEMENTATION USING PYTHON AND MYSQL
    # =========================================================================
    add_heading_num(doc, "4. Implementation Using Python and MySQL")
    add_body(
        doc,
        "The application backend is implemented in Python 3.12 using Flask and PyMySQL, configured through environment variables (.env) and backed by a Dockerized MySQL 8.0 container (docker-compose.yml on port 3307). All database interactions pass through a lightweight context manager in app/db.py that provides DictCursor row mapping, automatic transaction commit on success, and rollback on exceptions.",
    )

    add_code_block(
        doc,
        "app/db.py — Parameterized MySQL Connection & Transaction Manager",
        "def get_connection() -> pymysql.connections.Connection:\n"
        "    return pymysql.connect(\n"
        "        host=os.environ.get('MYSQL_HOST', '127.0.0.1'),\n"
        "        port=int(os.environ.get('MYSQL_PORT', '3307')),\n"
        "        user=os.environ.get('MYSQL_USER', 'flexora_user'),\n"
        "        password=os.environ.get('MYSQL_PASSWORD', 'flexora_pass'),\n"
        "        database=os.environ.get('MYSQL_DATABASE', 'flexora_db'),\n"
        "        charset='utf8mb4', cursorclass=DictCursor, autocommit=False,\n"
        "    )\n\n"
        "@contextmanager\n"
        "def db_cursor(commit: bool = False):\n"
        "    conn = get_connection()\n"
        "    try:\n"
        "        with conn.cursor() as cursor:\n"
        "            yield cursor\n"
        "        if commit: conn.commit()\n"
        "    except Exception:\n"
        "        conn.rollback(); raise\n"
        "    finally: conn.close()",
    )

    add_body(
        doc,
        "To prevent SQL injection and uphold Flexora's no-double-booking guarantee, every route uses %s parameter placeholders. Before inserting a reservation, app/app.py checks whether any Active booking overlaps the requested [start_time, end_time) interval on the target PC, calculates total_price = hourly_rate * duration_hours, inserts the row, and updates the seat status to Occupied within a single atomic transaction:",
    )

    add_code_block(
        doc,
        "app/app.py — Double-Booking Check, Atomic Booking INSERT & Seat Sync",
        "overlap = fetch_one(\n"
        "    \"SELECT booking_code FROM bookings WHERE pc_id = %s AND status = 'Active' \"\n"
        "    \"AND start_time < %s AND end_time > %s LIMIT 1\", (pc_id, end_dt, start_dt)\n"
        ")\n"
        "if overlap:\n"
        "    flash(f\"Time slot conflict: seat already reserved under {overlap['booking_code']}.\", 'danger')\n"
        "    return redirect(url_for('new_booking'))\n\n"
        "with db_cursor(commit=True) as cursor:\n"
        "    cursor.execute(\n"
        "        \"INSERT INTO bookings (booking_code, customer_id, club_id, pc_id, start_time, end_time, \"\n"
        "        \"duration_hours, hourly_rate_snapshot, total_price, status, notes) \"\n"
        "        \"VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Active', %s)\",\n"
        "        (booking_code, customer_id, pc['club_id'], pc_id, start_dt, end_dt,\n"
        "         duration_hours, hourly_rate, total_price, notes)\n"
        "    )\n"
        "    sync_pc_status(cursor, pc_id)",
    )

    # =========================================================================
    # 5. APPLICATION SCREENSHOTS
    # =========================================================================
    add_heading_num(doc, "5. Application Screenshots")
    add_body(
        doc,
        "Figures 2 through 5 show live screenshots captured directly from the running Flexora Flask application connected to MySQL 8.0 with seeded English data across three gaming clubs, fourteen workstations, eight customers, and ten reservations.",
        space_after=4,
    )

    # 2x2 Grid Table for Crisp, Space-Efficient Screenshots
    img_tbl = doc.add_table(rows=2, cols=2)
    img_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(img_tbl, "FFFFFF")
    shots = [
        (0, 0, "01_dashboard.png", "Figure 2: Operations Dashboard (Live MySQL KPIs & Revenue)"),
        (0, 1, "02_clubs_pcs.png", "Figure 3: Clubs & PC Workstations (Tariff & Specs CRUD)"),
        (1, 0, "03_create_booking.png", "Figure 4: Create Booking Form (Live Price Auto-Calculation)"),
        (1, 1, "04_bookings_list.png", "Figure 5: Bookings List (Search, Status Filters & Actions)"),
    ]
    for r_i, c_i, fname, cap in shots:
        cell = img_tbl.cell(r_i, c_i)
        set_cell_margins(cell, top=25, bottom=40, left=45, right=45)
        p1 = cell.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_after = Pt(2)
        p1.add_run().add_picture(os.path.join(SCREENSHOTS, fname), width=Inches(3.05))
        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_after = Pt(2)
        rc = p2.add_run(cap)
        rc.font.name = "Calibri"
        rc.font.size = Pt(9.5)
        rc.font.italic = True
        rc.font.color.rgb = RGB_MUTED

    # =========================================================================
    # 6. TESTING AND RESULTS
    # =========================================================================
    add_heading_num(doc, "6. Testing and Results")
    add_body(
        doc,
        "End-to-end verification was automated in app/test_crud.py using Python's unittest framework and Flask's test client executing real SQL queries against the live MySQL 8.0 container (flexora_db). All test cases executed cleanly with 100% pass rate (5 test methods covering 8 functional CRUD scenarios in ~4.0 seconds).",
        space_after=4,
    )

    test_rows = [
        ["TC-01", "READ (Health & Dashboard)", "GET /api/health and GET /", "HTTP 200; live KPIs & seeded row counts returned", "3 clubs, 14 PCs, 8 customers, 10 bookings rendered", "PASS"],
        ["TC-02", "CRUD (Clubs)", "Create, read, update, and delete 'Flexora QA Test Club'", "Row persisted, modified, and removed in clubs table", "All 4 SQL operations verified directly in MySQL", "PASS"],
        ["TC-03", "CRUD (PC Workstations)", "Create QA-99; update rate to $7.25 & status to Maintenance; delete", "Updated specs, tariff, status persisted; row deleted", "Verified rate 7.25, Maintenance status & clean delete", "PASS"],
        ["TC-04", "CRUD (Customers)", "Register Jordan Blake; search 'Jordan'; upgrade to VIP; delete", "Search returns record; tier updated; row removed", "Search matched, VIP saved, record deleted cleanly", "PASS"],
        ["TC-05", "CREATE (Booking + Calc)", "Book available PC for 3 hours ($3.50/hr)", "Booking saved with total_price=$10.50; PC -> Occupied", "Exact total $10.50 stored; PC status synced to Occupied", "PASS"],
        ["TC-06", "VALIDATION (No Overlap)", "Submit overlapping Active booking on same PC & window", "Request rejected with 'Time slot conflict' error", "Conflict detected; 0 duplicate rows inserted", "PASS"],
        ["TC-07", "UPDATE (Booking Status)", "POST /bookings/<id>/status with status='Completed'", "Status updated to Completed; PC released to Available", "Status='Completed' & PC synced back to Available", "PASS"],
        ["TC-08", "DELETE (Booking)", "POST /bookings/<id>/delete on test booking", "Booking row permanently removed from flexora_db", "SELECT returned None; count decremented by 1", "PASS"],
    ]
    add_styled_table(
        doc,
        ["Test ID", "Operation", "Input", "Expected Result", "Actual Result", "Status"],
        test_rows,
        col_widths=[0.62, 1.15, 1.55, 1.55, 1.55, 0.58],
        font_size=8.8,
    )

    # =========================================================================
    # 7. CONCLUSION
    # =========================================================================
    add_heading_num(doc, "7. Conclusion")
    add_body(
        doc,
        "The Flexora PC Club Booking & Management System successfully fulfills all System Analysis and Design objectives. By combining a normalized five-table MySQL 8.0 schema with a clean, direct PyMySQL and Flask web application, the system eliminates manual booking conflicts, enforces financial accuracy via rate snapshotting, and gives club operators real-time visibility into seat availability and revenue.",
    )
    add_body(
        doc,
        "Future enhancements planned beyond this mini-project include an interactive 2D floor-plan seat picker synchronized with live time windows, integrated online wallet and payment gateway processing, automated Telegram/SMS session reminders, and role-based access control for multi-branch club staff.",
    )

    # =========================================================================
    # 8. TEAM MEMBERS' ROLES AND CONTRIBUTIONS
    # =========================================================================
    add_heading_num(doc, "8. Team Members' Roles and Contributions")
    add_body(
        doc,
        "Table 3 documents the specific responsibilities and deliverables completed by each team member throughout the project lifecycle:",
        space_after=4,
    )

    team_rows = [
        ["Zafarali Zufaraliyev", "Team Leader", "Led system architecture and project coordination; implemented Flask backend routes, PyMySQL connection manager (db.py), transactional booking logic, overlap conflict checks, and Docker MySQL integration."],
        ["Adxam", "Database Designer", "Analyzed schema.dbml and designed the 3NF MySQL 8.0 relational schema (schema.sql), Entity-Relationship Diagram (erd.png), referential integrity constraints, parameterized SQL queries, and English seed dataset (seed.sql)."],
        ["Sardor", "UI/UX & Frontend Developer", "Adapted Flexora's Flat Blue visual design system (Deep Navy, Flexora Blue, Sky Blue) into responsive Flask templates, CRUD modals, live booking price summary calculator, and clean operator workflows."],
        ["Abdulaziz Azizov", "QA & Documentation Specialist", "Authored and executed the automated end-to-end CRUD test suite (test_crud.py), verified bug fixes against live MySQL, captured application screenshots, and compiled the final Word report, PowerPoint slides, and 5-minute defense script."],
    ]
    add_styled_table(
        doc,
        ["Team Member", "Role", "Key Contributions & Deliverables"],
        team_rows,
        col_widths=[1.55, 1.55, 3.90],
        font_size=9.8,
    )

    os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Generated academic report at: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
