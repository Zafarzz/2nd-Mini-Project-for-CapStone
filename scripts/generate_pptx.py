"""
Flexora — PowerPoint Presentation Generator (8 Slides, Widescreen 16:9)
Generates deliverables/Flexora_Presentation.pptx in Flexora's Flat Blue design system.
"""

import os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS = os.path.join(BASE_DIR, "screenshots")
OUT_PPTX = os.path.join(BASE_DIR, "deliverables", "Flexora_Presentation.pptx")

# Flexora Flat Blue Palette
DEEP_NAVY = RGBColor(0x0B, 0x1F, 0x3A)
NAVY_ELEV = RGBColor(0x12, 0x2B, 0x4D)
NAVY_BORDER = RGBColor(0x1E, 0x3A, 0x61)
FLEXORA_BLUE = RGBColor(0x1F, 0x6F, 0xEB)
SKY_BLUE = RGBColor(0x0E, 0xA5, 0xE9)
SKY_LIGHT = RGBColor(0x38, 0xBD, 0xF8)
CLOUD_WHITE = RGBColor(0xF4, 0xF7, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_LIGHT = RGBColor(0xD3, 0xDF, 0xEE)
TEXT_PRIMARY = RGBColor(0x0B, 0x1F, 0x3A)
TEXT_SECONDARY = RGBColor(0x4B, 0x61, 0x7E)
TEXT_MUTED_LIGHT = RGBColor(0x94, 0xAC, 0xC9)
GREEN_OK = RGBColor(0x15, 0x80, 0x3D)
GREEN_BG = RGBColor(0xDC, 0xFC, 0xE7)
BLUE_TINT = RGBColor(0xE0, 0xEA, 0xFF)

FONT_SANS = "Calibri"
FONT_MONO = "Consolas"


def set_slide_bg(slide, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, border_color=None, border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded:
        shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=14, bold=False, color=TEXT_PRIMARY,
                 align=PP_ALIGN.LEFT, font_name=FONT_SANS, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, font_size=14, color=TEXT_PRIMARY, space_after=8):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"▪  {lead}: "
            r1.font.name = FONT_SANS
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = DEEP_NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_SANS
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"▪  {item}"
            r.font.name = FONT_SANS
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def draw_flexora_logo(slide, left, top, size_in=0.55, on_dark=True):
    """Draw Flexora's modular Open-F vector logo mark."""
    s = size_in / 80.0
    ink = CLOUD_WHITE if on_dark else DEEP_NAVY
    dot_ink = DEEP_NAVY if on_dark else CLOUD_WHITE

    # Left vertical pillar
    r1 = add_rect(slide, left + Inches(10 * s), top + Inches(8 * s), Inches(16 * s), Inches(64 * s), ink, rounded=True)
    r1.adjustments[0] = 0.25
    # Top Flexora Blue bar
    r2 = add_rect(slide, left + Inches(32 * s), top + Inches(8 * s), Inches(38 * s), Inches(16 * s), FLEXORA_BLUE, rounded=True)
    r2.adjustments[0] = 0.45
    # Middle capsule
    r3 = add_rect(slide, left + Inches(32 * s), top + Inches(30 * s), Inches(28 * s), Inches(16 * s), ink, rounded=True)
    r3.adjustments[0] = 0.45
    # Dot inside capsule
    dot = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        left + Inches(47.5 * s),
        top + Inches(33.5 * s),
        Inches(9 * s),
        Inches(9 * s),
    )
    dot.fill.solid()
    dot.fill.fore_color.rgb = dot_ink
    dot.line.fill.background()


def add_slide_chrome(slide, slide_num: int, title: str, subtitle: str):
    """Standard header bar and subtle footer for content slides (2-8)."""
    set_slide_bg(slide, CLOUD_WHITE)
    # Top accent stripe
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.08), FLEXORA_BLUE)
    # Header white band
    add_rect(slide, Inches(0), Inches(0.08), Inches(13.333), Inches(1.02), WHITE)
    add_rect(slide, Inches(0), Inches(1.10), Inches(13.333), Inches(0.015), BORDER_LIGHT)

    draw_flexora_logo(slide, Inches(0.55), Inches(0.28), size_in=0.55, on_dark=False)
    add_text_box(slide, Inches(1.22), Inches(0.20), Inches(9.6), Inches(0.45), title,
                 font_size=24, bold=True, color=DEEP_NAVY)
    add_text_box(slide, Inches(1.22), Inches(0.65), Inches(9.8), Inches(0.32), subtitle,
                 font_size=12.5, bold=False, color=TEXT_SECONDARY)

    # Slide number pill on top-right
    pill = add_rect(slide, Inches(11.75), Inches(0.36), Inches(1.05), Inches(0.38), BLUE_TINT, rounded=True)
    pill.adjustments[0] = 0.45
    add_text_box(slide, Inches(11.75), Inches(0.36), Inches(1.05), Inches(0.38), f"{slide_num} / 8",
                 font_size=12, bold=True, color=FLEXORA_BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Bottom footer
    add_text_box(slide, Inches(0.55), Inches(7.12), Inches(8.5), Inches(0.28),
                 "Flexora — PC Club Booking & Management System  |  System Analysis and Design (2nd Mini Project)",
                 font_size=10, color=TEXT_SECONDARY)
    add_text_box(slide, Inches(10.0), Inches(7.12), Inches(2.8), Inches(0.28),
                 "IT Business Department", font_size=10, bold=True, color=DEEP_NAVY, align=PP_ALIGN.RIGHT)


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title & Team Members
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, DEEP_NAVY)

    # Decorative geometric accent bars (Flat Blue aesthetic)
    add_rect(s1, Inches(0), Inches(0), Inches(0.22), Inches(7.5), FLEXORA_BLUE)
    add_rect(s1, Inches(8.75), Inches(0), Inches(4.583), Inches(7.5), NAVY_ELEV)
    add_rect(s1, Inches(8.75), Inches(0), Inches(0.03), Inches(7.5), NAVY_BORDER)

    # Course pill
    course_pill = add_rect(s1, Inches(0.85), Inches(0.85), Inches(4.95), Inches(0.42), NAVY_ELEV, border_color=FLEXORA_BLUE, border_pt=1.2, rounded=True)
    course_pill.adjustments[0] = 0.45
    add_text_box(s1, Inches(0.85), Inches(0.85), Inches(4.95), Inches(0.42),
                 "SYSTEM ANALYSIS & DESIGN  ·  2ND MINI PROJECT",
                 font_size=11.5, bold=True, color=SKY_LIGHT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    draw_flexora_logo(s1, Inches(0.85), Inches(1.65), size_in=0.95, on_dark=True)
    add_text_box(s1, Inches(1.95), Inches(1.68), Inches(6.4), Inches(0.9),
                 "Flexora", font_size=50, bold=True, color=WHITE)
    add_text_box(s1, Inches(0.85), Inches(2.75), Inches(7.4), Inches(0.95),
                 "PC Club Booking & Management System",
                 font_size=26, bold=True, color=SKY_LIGHT)
    add_text_box(s1, Inches(0.85), Inches(3.75), Inches(7.2), Inches(1.0),
                 "Full-Stack Relational Database Application Built with Python (Flask) and MySQL 8.0 for Multi-Club Seat Reservation, Hardware Inventory, and Revenue Analytics.",
                 font_size=15, color=TEXT_MUTED_LIGHT)

    # Tech stack pills
    for idx, label in enumerate(["Python 3.12", "Flask Web App", "MySQL 8.0", "PyMySQL CRUD"]):
        bx = Inches(0.85 + idx * 1.82)
        p = add_rect(s1, bx, Inches(5.15), Inches(1.68), Inches(0.42), NAVY_ELEV, border_color=NAVY_BORDER, rounded=True)
        p.adjustments[0] = 0.35
        add_text_box(s1, bx, Inches(5.15), Inches(1.68), Inches(0.42), label,
                     font_size=12, bold=True, color=CLOUD_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text_box(s1, Inches(0.85), Inches(6.45), Inches(7.0), Inches(0.4),
                 "IT Business Department  ·  Academic Year 2026", font_size=12.5, color=TEXT_MUTED_LIGHT)

    # Right panel: Team Members
    add_text_box(s1, Inches(9.15), Inches(0.95), Inches(3.8), Inches(0.45),
                 "PROJECT TEAM", font_size=13, bold=True, color=SKY_LIGHT)
    add_rect(s1, Inches(9.15), Inches(1.40), Inches(1.1), Inches(0.05), FLEXORA_BLUE)

    team = [
        ("Zafarali Zufaraliyev", "Team Leader", "System Architecture, Project Management, Backend & Python–MySQL"),
        ("Adxam", "Database Designer", "ERD, MySQL Schema Design, SQL Queries & Seed Data"),
        ("Sardor", "UI/UX & Frontend Developer", "User Interface Design, Screens & User Flow"),
        ("Abdulaziz Azizov", "QA & Documentation Specialist", "CRUD Testing, Bug Fixing, Report & Presentation"),
    ]
    for i, (name, role, desc) in enumerate(team):
        cy = Inches(1.75 + i * 1.32)
        add_rect(s1, Inches(9.15), cy, Inches(3.7), Inches(1.14), DEEP_NAVY, border_color=NAVY_BORDER, border_pt=1.2, rounded=True)
        add_rect(s1, Inches(9.15), cy + Inches(0.18), Inches(0.07), Inches(0.78), FLEXORA_BLUE)
        add_text_box(s1, Inches(9.35), cy + Inches(0.10), Inches(3.38), Inches(0.32), name,
                     font_size=15, bold=True, color=WHITE)
        add_text_box(s1, Inches(9.35), cy + Inches(0.40), Inches(3.38), Inches(0.26), role,
                     font_size=11.5, bold=True, color=SKY_LIGHT)
        add_text_box(s1, Inches(9.35), cy + Inches(0.66), Inches(3.38), Inches(0.42), desc,
                     font_size=10, color=TEXT_MUTED_LIGHT)

    # =========================================================================
    # SLIDE 2: Project Purpose & Objectives
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_slide_chrome(s2, 2, "Project Purpose & Objectives", "Addressing operational bottlenecks in PC gaming clubs through structured database management")

    # Left Card: Problem Context
    add_rect(s2, Inches(0.55), Inches(1.36), Inches(5.85), Inches(2.68), WHITE, border_color=BORDER_LIGHT, rounded=True)
    add_rect(s2, Inches(0.55), Inches(1.36), Inches(5.85), Inches(0.08), RGBColor(0xEF, 0x44, 0x44))
    add_text_box(s2, Inches(0.80), Inches(1.56), Inches(5.3), Inches(0.36), "Business Problem", font_size=17, bold=True, color=DEEP_NAVY)
    add_bullets(s2, Inches(0.80), Inches(1.98), Inches(5.35), Inches(1.92), [
        "Manual booking logs & spreadsheets cause overlapping seat reservations.",
        "Operators lack real-time visibility into available vs. maintenance PCs.",
        "Inconsistent tariff calculation across Standard, VIP, and Bootcamp zones.",
        "No centralized history of customer visits, preferences, or club revenue.",
    ], font_size=11.8, color=TEXT_SECONDARY, space_after=6)

    # Right Card: Flexora Solution
    add_rect(s2, Inches(6.90), Inches(1.36), Inches(5.88), Inches(2.68), DEEP_NAVY, border_color=FLEXORA_BLUE, border_pt=1.5, rounded=True)
    add_rect(s2, Inches(6.90), Inches(1.36), Inches(5.88), Inches(0.08), SKY_BLUE)
    add_text_box(s2, Inches(7.15), Inches(1.56), Inches(5.3), Inches(0.36), "The Flexora Solution", font_size=17, bold=True, color=WHITE)
    sol_tb = s2.shapes.add_textbox(Inches(7.15), Inches(1.98), Inches(5.35), Inches(1.92))
    tf = sol_tb.text_frame
    tf.word_wrap = True
    sol_items = [
        "Centralized MySQL 8.0 relational database for clubs, zones, seats & bookings.",
        "Automated double-booking validation on overlapping Active time slots.",
        "Instant price calculation & rate snapshotting at reservation creation time.",
        "Real-time KPI dashboard aggregating occupancy and revenue directly from SQL.",
    ]
    for idx, txt in enumerate(sol_items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = f"✓  {txt}"
        r.font.name = FONT_SANS
        r.font.size = Pt(11.8)
        r.font.color.rgb = CLOUD_WHITE

    # Bottom 4 Objective Cards
    add_text_box(s2, Inches(0.55), Inches(4.26), Inches(6.0), Inches(0.34), "Core Project Objectives", font_size=16, bold=True, color=DEEP_NAVY)
    objectives = [
        ("01", "Normalized Schema", "Adapt the production Flexora schema into a clean 5-table 3NF MySQL design with strict PK/FK integrity."),
        ("02", "Full SQL CRUD", "Implement Create, Read, Update, and Delete workflows using pure parameterized SQL via PyMySQL."),
        ("03", "Booking Automation", "Auto-calculate total price, block conflicting time ranges, and synchronize PC seat status automatically."),
        ("04", "Verified Quality", "Validate all database operations and business rules with automated end-to-end tests against live MySQL."),
    ]
    for i, (num, heading, desc) in enumerate(objectives):
        ox = Inches(0.55 + i * 3.12)
        add_rect(s2, ox, Inches(4.68), Inches(2.92), Inches(2.14), WHITE, border_color=BORDER_LIGHT, rounded=True)
        badge = add_rect(s2, ox + Inches(0.20), Inches(4.86), Inches(0.54), Inches(0.36), BLUE_TINT, rounded=True)
        badge.adjustments[0] = 0.35
        add_text_box(s2, ox + Inches(0.20), Inches(4.86), Inches(0.54), Inches(0.36), num,
                     font_size=13, bold=True, color=FLEXORA_BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, font_name=FONT_MONO)
        add_text_box(s2, ox + Inches(0.20), Inches(5.32), Inches(2.52), Inches(0.34), heading,
                     font_size=15, bold=True, color=DEEP_NAVY)
        add_text_box(s2, ox + Inches(0.20), Inches(5.68), Inches(2.52), Inches(0.95), desc,
                     font_size=11.8, color=TEXT_SECONDARY)

    # =========================================================================
    # SLIDE 3: Main Features & Functions (CRUD Overview)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_slide_chrome(s3, 3, "Main Features & Functions (CRUD Overview)", "Four integrated web modules delivering complete Create, Read, Update, and Delete capabilities")

    modules = [
        ("1. Operations Dashboard", "READ · LIVE KPI", FLEXORA_BLUE, [
            ("Live KPI Cards", "Total clubs, available/total PCs, active bookings, and total revenue."),
            ("Club Capacity Table", "Per-venue occupancy progress bars and revenue totals via GROUP BY."),
            ("Recent Reservations", "Immediate visibility into active and recently completed sessions."),
        ]),
        ("2. Clubs & PC Seats", "FULL CRUD", SKY_BLUE, [
            ("Multi-Club Management", "Add, edit, and remove clubs with operating hours and city details."),
            ("Seat & Tariff Control", "Create PC seats, edit GPU/CPU specs, adjust hourly rates, and toggle status."),
            ("Live Filtering", "Filter workstation inventory by venue or status (Available, Occupied, Maintenance)."),
        ]),
        ("3. Customer Directory", "FULL CRUD", DEEP_NAVY, [
            ("Player Profiles", "Register customers with unique phone numbers, emails, and membership tiers."),
            ("Tier Segmentation", "Filter by VIP, Gold, Silver, or Regular tiers plus instant keyword search."),
            ("Spending Analytics", "Displays lifetime booking count and total spend per player via LEFT JOIN."),
        ]),
        ("4. Bookings (Core Module)", "FULL CRUD", GREEN_OK, [
            ("Smart Booking Form", "Dynamic club-to-PC dropdowns and real-time total price calculation."),
            ("No Double-Booking", "Server-side overlap check blocks conflicting Active reservations on the same PC."),
            ("Status Lifecycle", "Search/filter bookings, complete or cancel sessions (auto-releasing seats), or delete."),
        ]),
    ]

    positions = [
        (Inches(0.55), Inches(1.42)),
        (Inches(6.82), Inches(1.42)),
        (Inches(0.55), Inches(4.26)),
        (Inches(6.82), Inches(4.26)),
    ]
    for (title, badge_txt, accent, bullets), (mx, my) in zip(modules, positions):
        add_rect(s3, mx, my, Inches(5.96), Inches(2.60), WHITE, border_color=BORDER_LIGHT, rounded=True)
        add_rect(s3, mx, my, Inches(0.10), Inches(2.60), accent)
        add_text_box(s3, mx + Inches(0.28), my + Inches(0.20), Inches(3.85), Inches(0.36), title,
                     font_size=16, bold=True, color=DEEP_NAVY)
        b = add_rect(s3, mx + Inches(4.22), my + Inches(0.20), Inches(1.54), Inches(0.32), CLOUD_WHITE, border_color=BORDER_LIGHT, rounded=True)
        b.adjustments[0] = 0.45
        add_text_box(s3, mx + Inches(4.22), my + Inches(0.20), Inches(1.54), Inches(0.32), badge_txt,
                     font_size=9.5, bold=True, color=accent, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, font_name=FONT_MONO)
        add_bullets(s3, mx + Inches(0.28), my + Inches(0.70), Inches(5.48), Inches(1.78), bullets,
                    font_size=12, color=TEXT_SECONDARY, space_after=7)

    # =========================================================================
    # SLIDE 4: Database Design (ERD + Tables & Relationships)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_slide_chrome(s4, 4, "Database Design — MySQL 8.0 Relational Schema", "Normalized 5-table schema (flexora_db) adapted from Flexora's production schema.dbml")

    # Left: High-res ERD image card
    add_rect(s4, Inches(0.55), Inches(1.36), Inches(8.65), Inches(5.52), WHITE, border_color=BORDER_LIGHT, rounded=True)
    s4.shapes.add_picture(os.path.join(SCREENSHOTS, "erd.png"), Inches(0.67), Inches(1.48), width=Inches(8.41))

    # Right: Schema Highlights & Relationships
    add_rect(s4, Inches(9.40), Inches(1.36), Inches(3.38), Inches(5.52), DEEP_NAVY, border_color=FLEXORA_BLUE, border_pt=1.2, rounded=True)
    add_text_box(s4, Inches(9.62), Inches(1.54), Inches(2.95), Inches(0.34), "Schema Architecture", font_size=15.5, bold=True, color=WHITE)
    add_rect(s4, Inches(9.62), Inches(1.90), Inches(0.9), Inches(0.05), SKY_BLUE)

    schema_notes = [
        ("5 Core Tables (3NF)", "clubs, zones, pcs, customers, and bookings on InnoDB."),
        ("6 Foreign Keys", "CASCADE from clubs → zones → pcs; RESTRICT on bookings to protect financial history."),
        ("Rate Snapshotting", "hourly_rate_snapshot preserves exact billed price even if tariffs change later."),
        ("Data Constraints", "CHECK (end_time > start_time, price > 0), UNIQUE seat numbers, phone, & codes."),
        ("Conflict Safety", "Indexed (pc_id, start_time, end_time) enables fast overlap checks."),
    ]
    tb4 = s4.shapes.add_textbox(Inches(9.62), Inches(2.06), Inches(2.98), Inches(4.65))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    for idx, (head, body) in enumerate(schema_notes):
        p = tf4.paragraphs[0] if idx == 0 else tf4.add_paragraph()
        p.space_after = Pt(6.5)
        r1 = p.add_run()
        r1.text = f"{head}\n"
        r1.font.name = FONT_SANS
        r1.font.size = Pt(12)
        r1.font.bold = True
        r1.font.color.rgb = SKY_LIGHT
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_SANS
        r2.font.size = Pt(10.3)
        r2.font.color.rgb = CLOUD_WHITE

    # =========================================================================
    # SLIDE 5: Application Screenshots & User Interface
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_slide_chrome(s5, 5, "Application Screenshots & User Interface", "Live screenshots of Flexora running on Flask + MySQL 8.0 in the Flat Blue design system")

    gallery = [
        ("01_dashboard.png", "1. Operations Dashboard — Live MySQL KPIs & Revenue", Inches(0.55), Inches(1.36)),
        ("02_clubs_pcs.png", "2. Clubs & PC Workstations — Inventory & Tariff CRUD", Inches(6.82), Inches(1.36)),
        ("03_create_booking.png", "3. Create Booking — Auto-Calculated Price Summary", Inches(0.55), Inches(4.22)),
        ("04_bookings_list.png", "4. Bookings List — Search, Status Filters & Actions", Inches(6.82), Inches(4.22)),
    ]
    img_h = 2.12
    img_w = img_h * (1440.0 / 900.0)  # 3.392 in
    for fname, caption, gx, gy in gallery:
        add_rect(s5, gx, gy, Inches(5.96), Inches(2.70), WHITE, border_color=BORDER_LIGHT, rounded=True)
        img_x = gx + Inches((5.96 - img_w) / 2.0)
        # Subtle frame around centered screenshot
        add_rect(s5, img_x - Inches(0.02), gy + Inches(0.09), Inches(img_w + 0.04), Inches(img_h + 0.04), CLOUD_WHITE, border_color=BORDER_LIGHT, border_pt=0.75)
        s5.shapes.add_picture(os.path.join(SCREENSHOTS, fname), img_x, gy + Inches(0.11), height=Inches(img_h))
        add_rect(s5, gx + Inches(0.02), gy + Inches(2.30), Inches(5.92), Inches(0.38), CLOUD_WHITE)
        add_text_box(s5, gx + Inches(0.14), gy + Inches(2.33), Inches(5.68), Inches(0.32), caption,
                     font_size=11.5, bold=True, color=DEEP_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # =========================================================================
    # SLIDE 6: Python–MySQL Database Connection & Implementation
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_slide_chrome(s6, 6, "Python–MySQL Connection & CRUD", "Direct parameterized SQL queries with PyMySQL—transparent, secure, and transaction-safe")

    # Left code panel: db.py
    add_rect(s6, Inches(0.55), Inches(1.38), Inches(5.85), Inches(4.40), DEEP_NAVY, border_color=NAVY_BORDER, rounded=True)
    add_rect(s6, Inches(0.55), Inches(1.38), Inches(5.85), Inches(0.40), NAVY_ELEV)
    add_text_box(s6, Inches(0.75), Inches(1.42), Inches(5.2), Inches(0.32), "db.py — MySQL Connection & Context Manager",
                 font_size=11.5, bold=True, color=SKY_LIGHT, font_name=FONT_MONO)

    code_db = (
        "import pymysql\n"
        "from pymysql.cursors import DictCursor\n\n"
        "def get_connection():\n"
        "    return pymysql.connect(\n"
        "        host=os.environ.get('MYSQL_HOST', '127.0.0.1'),\n"
        "        port=int(os.environ.get('MYSQL_PORT', '3307')),\n"
        "        user=os.environ.get('MYSQL_USER', 'flexora_user'),\n"
        "        password=os.environ.get('MYSQL_PASSWORD'),\n"
        "        database='flexora_db',\n"
        "        cursorclass=DictCursor, autocommit=False,\n"
        "    )\n\n"
        "@contextmanager\n"
        "def db_cursor(commit=False):\n"
        "    conn = get_connection()\n"
        "    try:\n"
        "        with conn.cursor() as cursor:\n"
        "            yield cursor\n"
        "        if commit: conn.commit()\n"
        "    except Exception:\n"
        "        conn.rollback(); raise\n"
        "    finally: conn.close()"
    )
    add_text_box(s6, Inches(0.75), Inches(1.88), Inches(5.48), Inches(3.80), code_db,
                 font_size=9.4, color=CLOUD_WHITE, font_name=FONT_MONO)

    # Right code panel: app.py SQL CRUD
    add_rect(s6, Inches(6.65), Inches(1.38), Inches(6.13), Inches(4.40), DEEP_NAVY, border_color=FLEXORA_BLUE, border_pt=1.3, rounded=True)
    add_rect(s6, Inches(6.65), Inches(1.38), Inches(6.13), Inches(0.40), NAVY_ELEV)
    add_text_box(s6, Inches(6.85), Inches(1.42), Inches(5.6), Inches(0.32), "app.py — Parameterized Overlap Check & INSERT",
                 font_size=11.5, bold=True, color=SKY_LIGHT, font_name=FONT_MONO)

    code_crud = (
        "# 1. Prevent double-booking on the same PC seat\n"
        "overlap = fetch_one(\"\"\"\n"
        "    SELECT booking_code FROM bookings\n"
        "    WHERE pc_id = %s AND status = 'Active'\n"
        "      AND start_time < %s AND end_time > %s\n"
        "\"\"\", (pc_id, end_dt, start_dt))\n\n"
        "# 2. Insert reservation & sync seat status atomically\n"
        "with db_cursor(commit=True) as cursor:\n"
        "    cursor.execute(\"\"\"\n"
        "        INSERT INTO bookings (\n"
        "            booking_code, customer_id, club_id, pc_id,\n"
        "            start_time, end_time, duration_hours,\n"
        "            hourly_rate_snapshot, total_price, status\n"
        "        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'Active')\n"
        "    \"\"\", (code, cust_id, club_id, pc_id,\n"
        "          start_dt, end_dt, hours, rate, total))\n"
        "    sync_pc_status(cursor, pc_id)"
    )
    add_text_box(s6, Inches(6.85), Inches(1.88), Inches(5.75), Inches(3.80), code_crud,
                 font_size=9.4, color=CLOUD_WHITE, font_name=FONT_MONO)

    # Bottom 3 Architecture Pillars
    pillars = [
        ("Parameterized Queries (%s)", "All user inputs are bound safely via PyMySQL parameters, eliminating SQL injection risk."),
        ("ACID Transactions", "Multi-table booking writes and PC status updates commit atomically or roll back cleanly."),
        ("Zero ORM Overhead", "Direct SQL makes every SELECT, INSERT, UPDATE, and DELETE transparent and auditable."),
    ]
    for i, (pt, pd) in enumerate(pillars):
        px = Inches(0.55 + i * 4.18)
        add_rect(s6, px, Inches(5.94), Inches(3.92), Inches(1.02), WHITE, border_color=BORDER_LIGHT, rounded=True)
        add_text_box(s6, px + Inches(0.18), Inches(6.04), Inches(3.56), Inches(0.30), pt, font_size=13, bold=True, color=FLEXORA_BLUE)
        add_text_box(s6, px + Inches(0.18), Inches(6.34), Inches(3.56), Inches(0.56), pd, font_size=11, color=TEXT_SECONDARY)

    # =========================================================================
    # SLIDE 7: Live Demonstration Workflow
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_slide_chrome(s7, 7, "Live Demonstration Workflow", "End-to-end verification across the Flask UI and live MySQL 8.0 database in 90 seconds")

    steps = [
        ("STEP 1", "Create Booking", FLEXORA_BLUE,
         "Open /bookings/new, pick Sophia Lin + PRO-01 ($8.00/hr) for 3h, verify auto-calculated $24.00 total, and submit."),
        ("STEP 2", "Verify in MySQL", DEEP_NAVY,
         "Run SELECT on bookings & pcs in MySQL CLI to confirm FLX-1011 is stored and PRO-01 status switched to Occupied."),
        ("STEP 3", "Update Lifecycle", SKY_BLUE,
         "Search FLX-1011 on /bookings and click Complete. Observe status update to Completed and seat release to Available."),
        ("STEP 4", "Delete & Confirm", GREEN_OK,
         "Delete the demo booking in UI and re-run SELECT COUNT(*) in MySQL to verify permanent removal."),
    ]
    for i, (st, head, col, desc) in enumerate(steps):
        sx = Inches(0.55 + i * 3.12)
        add_rect(s7, sx, Inches(1.55), Inches(2.86), Inches(3.15), WHITE, border_color=BORDER_LIGHT, rounded=True)
        add_rect(s7, sx, Inches(1.55), Inches(2.86), Inches(0.52), col)
        add_text_box(s7, sx + Inches(0.16), Inches(1.62), Inches(2.54), Inches(0.38), st,
                     font_size=13, bold=True, color=WHITE, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_text_box(s7, sx + Inches(0.18), Inches(2.22), Inches(2.50), Inches(0.38), head,
                     font_size=16, bold=True, color=DEEP_NAVY)
        add_text_box(s7, sx + Inches(0.18), Inches(2.68), Inches(2.50), Inches(1.80), desc,
                     font_size=12.5, color=TEXT_SECONDARY)
        # Arrow between cards
        if i < 3:
            add_text_box(s7, sx + Inches(2.86), Inches(2.90), Inches(0.26), Inches(0.45), "→",
                         font_size=22, bold=True, color=FLEXORA_BLUE, align=PP_ALIGN.CENTER)

    # Bottom QA Verification Banner
    add_rect(s7, Inches(0.55), Inches(5.05), Inches(12.23), Inches(1.80), DEEP_NAVY, border_color=FLEXORA_BLUE, border_pt=1.2, rounded=True)
    badge_qa = add_rect(s7, Inches(0.82), Inches(5.32), Inches(2.35), Inches(0.40), GREEN_BG, rounded=True)
    badge_qa.adjustments[0] = 0.45
    add_text_box(s7, Inches(0.82), Inches(5.32), Inches(2.35), Inches(0.40), "✓  5 / 5 TESTS PASSED",
                 font_size=12, bold=True, color=GREEN_OK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, font_name=FONT_MONO)
    add_text_box(s7, Inches(3.38), Inches(5.32), Inches(9.1), Inches(0.40),
                 "Automated CRUD Verification Suite (app/test_crud.py)", font_size=17, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_text_box(s7, Inches(0.82), Inches(5.88), Inches(11.65), Inches(0.82),
                 "Verified directly against live MySQL 8.0 (flexora_db): Dashboard KPI read · Club CRUD · PC Seat specs/tariff/status CRUD · Customer search & CRUD · Booking creation, auto-pricing, double-booking conflict rejection, status synchronization, and deletion.",
                 font_size=12.5, color=TEXT_MUTED_LIGHT)

    # =========================================================================
    # SLIDE 8: Conclusion & Future Improvements
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_slide_chrome(s8, 8, "Conclusion & Future Improvements", "Delivering a reliable foundation for PC club operations with clear pathways for expansion")

    # Left: Key Achievements
    add_rect(s8, Inches(0.55), Inches(1.42), Inches(5.85), Inches(3.95), WHITE, border_color=BORDER_LIGHT, rounded=True)
    add_rect(s8, Inches(0.55), Inches(1.42), Inches(5.85), Inches(0.08), GREEN_OK)
    add_text_box(s8, Inches(0.80), Inches(1.66), Inches(5.3), Inches(0.40), "Key Achievements", font_size=18, bold=True, color=DEEP_NAVY)
    add_bullets(s8, Inches(0.80), Inches(2.16), Inches(5.35), Inches(3.05), [
        ("Clean Relational Design", "Normalized 5-table MySQL 8.0 database adapted from Flexora's production schema."),
        ("Complete Working CRUD", "Full Create, Read, Update, and Delete workflows across Clubs, PCs, Customers, and Bookings."),
        ("Business Rule Enforcement", "Automatic price calculation, rate snapshotting, seat status sync, and overlap rejection."),
        ("100% Automated Verification", "All end-to-end CRUD tests pass reliably against live Dockerized MySQL 8.0."),
    ], font_size=13, color=TEXT_SECONDARY, space_after=11)

    # Right: Future Improvements
    add_rect(s8, Inches(6.75), Inches(1.42), Inches(6.03), Inches(3.95), WHITE, border_color=BORDER_LIGHT, rounded=True)
    add_rect(s8, Inches(6.75), Inches(1.42), Inches(6.03), Inches(0.08), FLEXORA_BLUE)
    add_text_box(s8, Inches(7.00), Inches(1.66), Inches(5.5), Inches(0.40), "Future Improvements", font_size=18, bold=True, color=DEEP_NAVY)
    add_bullets(s8, Inches(7.00), Inches(2.16), Inches(5.55), Inches(3.05), [
        ("Interactive Floor-Plan Map", "Visual 2D grid seat picker synced with real-time time-window availability."),
        ("Online Payments & Wallets", "Integrate card/mobile wallet top-ups, promo codes, and digital receipts."),
        ("Role-Based Access Control", "Dedicated login portals for super-admins, club managers, and front-desk cashiers."),
        ("Notifications & Analytics", "Automated SMS/Telegram booking reminders and peak-hour occupancy forecasting."),
    ], font_size=13, color=TEXT_SECONDARY, space_after=11)

    # Thank You Banner
    add_rect(s8, Inches(0.55), Inches(5.60), Inches(12.23), Inches(1.30), DEEP_NAVY, rounded=True)
    draw_flexora_logo(s8, Inches(0.85), Inches(5.92), size_in=0.65, on_dark=True)
    add_text_box(s8, Inches(1.68), Inches(5.80), Inches(6.5), Inches(0.46), "Thank You — Questions & Live Demo",
                 font_size=22, bold=True, color=WHITE)
    add_text_box(s8, Inches(1.68), Inches(6.28), Inches(9.5), Inches(0.38),
                 "Team Flexora:  Zafarali Zufaraliyev  ·  Adxam  ·  Sardor  ·  Abdulaziz Azizov",
                 font_size=13, color=SKY_LIGHT)

    os.makedirs(os.path.dirname(OUT_PPTX), exist_ok=True)
    prs.save(OUT_PPTX)
    print(f"Generated 8-slide presentation at: {OUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
