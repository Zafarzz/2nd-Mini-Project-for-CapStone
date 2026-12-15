"""
Flexora — PC Club Booking & Management System
Flask Web Application with Direct Python-MySQL Parameterized SQL CRUD.
"""

import os
from datetime import datetime, timedelta
from decimal import Decimal
import pymysql
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from db import db_cursor, execute_write, fetch_all, fetch_one

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "flexora-sad-mini-project-secret-key")


# =============================================================================
# Helper Functions
# =============================================================================

def generate_booking_code() -> str:
    """Generate the next sequential Flexora booking code (e.g., FLX-1011)."""
    row = fetch_one("SELECT COALESCE(MAX(booking_id), 0) AS max_id FROM bookings")
    next_num = 1001 + int(row["max_id"])
    return f"FLX-{next_num}"


def sync_pc_status(cursor, pc_id: int) -> None:
    """
    Synchronize a PC's operational status with its active bookings.
    Maintenance seats are never overwritten automatically.
    """
    cursor.execute("SELECT status FROM pcs WHERE pc_id = %s", (pc_id,))
    pc = cursor.fetchone()
    if not pc or pc["status"] == "Maintenance":
        return

    cursor.execute(
        "SELECT COUNT(*) AS cnt FROM bookings WHERE pc_id = %s AND status = 'Active'",
        (pc_id,),
    )
    active_count = cursor.fetchone()["cnt"]
    new_status = "Occupied" if active_count > 0 else "Available"
    cursor.execute("UPDATE pcs SET status = %s WHERE pc_id = %s", (new_status, pc_id))


# =============================================================================
# 1. DASHBOARD — Live KPIs & Overview from MySQL
# =============================================================================

@app.route("/")
def dashboard():
    """Render main dashboard with real-time aggregate metrics from MySQL."""
    stats = fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM clubs WHERE is_active = 1)                   AS total_clubs,
            (SELECT COUNT(*) FROM pcs)                                         AS total_pcs,
            (SELECT COUNT(*) FROM pcs WHERE status = 'Available')              AS available_pcs,
            (SELECT COUNT(*) FROM pcs WHERE status = 'Occupied')               AS occupied_pcs,
            (SELECT COUNT(*) FROM pcs WHERE status = 'Maintenance')            AS maintenance_pcs,
            (SELECT COUNT(*) FROM customers WHERE is_active = 1)               AS total_customers,
            (SELECT COUNT(*) FROM bookings WHERE status = 'Active')            AS active_bookings,
            (SELECT COUNT(*) FROM bookings WHERE status = 'Completed')         AS completed_bookings,
            (SELECT COALESCE(SUM(total_price), 0)
             FROM bookings WHERE status IN ('Active', 'Completed'))            AS total_revenue
        """
    )

    club_summary = fetch_all(
        """
        SELECT
            c.club_id,
            c.name,
            c.city,
            COUNT(DISTINCT p.pc_id) AS total_pcs,
            SUM(CASE WHEN p.status = 'Available' THEN 1 ELSE 0 END) AS available_pcs,
            SUM(CASE WHEN p.status = 'Occupied' THEN 1 ELSE 0 END)  AS occupied_pcs,
            COALESCE(
                (SELECT SUM(b.total_price)
                 FROM bookings b
                 WHERE b.club_id = c.club_id AND b.status IN ('Active', 'Completed')),
                0
            ) AS revenue
        FROM clubs c
        LEFT JOIN pcs p ON p.club_id = c.club_id
        GROUP BY c.club_id, c.name, c.city
        ORDER BY c.club_id ASC
        """
    )

    recent_bookings = fetch_all(
        """
        SELECT
            b.booking_id,
            b.booking_code,
            cu.full_name AS customer_name,
            cu.membership_tier,
            cl.name AS club_name,
            p.seat_number,
            z.zone_type,
            b.start_time,
            b.end_time,
            b.duration_hours,
            b.total_price,
            b.status
        FROM bookings b
        JOIN customers cu ON cu.customer_id = b.customer_id
        JOIN clubs cl     ON cl.club_id = b.club_id
        JOIN pcs p        ON p.pc_id = b.pc_id
        JOIN zones z      ON z.zone_id = p.zone_id
        ORDER BY FIELD(b.status, 'Active', 'Completed', 'Cancelled'), b.booking_id DESC
        LIMIT 6
        """
    )

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        stats=stats,
        club_summary=club_summary,
        recent_bookings=recent_bookings,
    )


# =============================================================================
# 2. CLUBS & PCS (SEATS) — Full CRUD
# =============================================================================

@app.route("/clubs")
def clubs_pcs():
    """Display all gaming clubs, zones, and PC workstations with filtering."""
    selected_club = request.args.get("club_id", "").strip()
    selected_status = request.args.get("status", "").strip()

    clubs = fetch_all(
        """
        SELECT
            c.*,
            COUNT(p.pc_id) AS pc_count,
            SUM(CASE WHEN p.status = 'Available' THEN 1 ELSE 0 END) AS free_count
        FROM clubs c
        LEFT JOIN pcs p ON p.club_id = c.club_id
        GROUP BY c.club_id
        ORDER BY c.club_id ASC
        """
    )

    zones = fetch_all(
        """
        SELECT z.*, c.name AS club_name
        FROM zones z
        JOIN clubs c ON c.club_id = z.club_id
        ORDER BY z.club_id ASC, z.price_per_hour ASC
        """
    )

    pc_sql = """
        SELECT
            p.pc_id,
            p.club_id,
            p.zone_id,
            p.seat_number,
            p.specs,
            p.hourly_rate,
            p.status,
            c.name AS club_name,
            z.name AS zone_name,
            z.zone_type
        FROM pcs p
        JOIN clubs c ON c.club_id = p.club_id
        JOIN zones z ON z.zone_id = p.zone_id
        WHERE 1 = 1
    """
    params = []
    if selected_club:
        pc_sql += " AND p.club_id = %s"
        params.append(int(selected_club))
    if selected_status in ("Available", "Occupied", "Maintenance"):
        pc_sql += " AND p.status = %s"
        params.append(selected_status)

    pc_sql += " ORDER BY c.club_id ASC, p.seat_number ASC"
    pcs = fetch_all(pc_sql, tuple(params))

    return render_template(
        "clubs_pcs.html",
        active_page="clubs",
        clubs=clubs,
        zones=zones,
        pcs=pcs,
        selected_club=selected_club,
        selected_status=selected_status,
    )


@app.route("/clubs/create", methods=["POST"])
def create_club():
    """Insert a new gaming club and a default Standard zone into MySQL."""
    name = request.form.get("name", "").strip()
    city = request.form.get("city", "").strip()
    address = request.form.get("address", "").strip()
    phone = request.form.get("phone", "").strip()
    opens_at = request.form.get("opens_at", "09:00").strip()
    closes_at = request.form.get("closes_at", "23:00").strip()

    if not all([name, city, address, phone]):
        flash("All club fields are required.", "danger")
        return redirect(url_for("clubs_pcs"))

    try:
        with db_cursor(commit=True) as cursor:
            cursor.execute(
                """
                INSERT INTO clubs (name, city, address, phone, opens_at, closes_at, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, 1)
                """,
                (name, city, address, phone, opens_at, closes_at),
            )
            club_id = cursor.lastrowid
            # Create a default Standard zone so PCs can be added immediately
            cursor.execute(
                """
                INSERT INTO zones (club_id, name, zone_type, price_per_hour, gpu, cpu, ram_gb, monitor_hz)
                VALUES (%s, 'Standard Hall', 'Standard', 3.50, 'RTX 4060 8GB', 'Intel Core i5-14600K', 32, 240)
                """,
                (club_id,),
            )
        flash(f"Club '{name}' created successfully.", "success")
    except pymysql.IntegrityError:
        flash(f"A club named '{name}' already exists in {city}.", "danger")

    return redirect(url_for("clubs_pcs"))


@app.route("/clubs/<int:club_id>/update", methods=["POST"])
def update_club(club_id: int):
    """Update an existing club's details."""
    name = request.form.get("name", "").strip()
    city = request.form.get("city", "").strip()
    address = request.form.get("address", "").strip()
    phone = request.form.get("phone", "").strip()
    opens_at = request.form.get("opens_at", "09:00").strip()
    closes_at = request.form.get("closes_at", "23:00").strip()

    try:
        execute_write(
            """
            UPDATE clubs
            SET name = %s, city = %s, address = %s, phone = %s,
                opens_at = %s, closes_at = %s
            WHERE club_id = %s
            """,
            (name, city, address, phone, opens_at, closes_at, club_id),
        )
        flash(f"Club '{name}' updated successfully.", "success")
    except pymysql.IntegrityError as exc:
        flash(f"Could not update club: {exc.args[1]}", "danger")

    return redirect(url_for("clubs_pcs"))


@app.route("/clubs/<int:club_id>/delete", methods=["POST"])
def delete_club(club_id: int):
    """Delete a club if it has no linked bookings."""
    try:
        execute_write("DELETE FROM clubs WHERE club_id = %s", (club_id,))
        flash("Club deleted successfully.", "success")
    except pymysql.IntegrityError:
        flash("Cannot delete club with existing bookings. Remove its bookings first.", "danger")
    return redirect(url_for("clubs_pcs"))


@app.route("/pcs/create", methods=["POST"])
def create_pc():
    """Add a new PC workstation (seat) to a club and zone."""
    zone_id = int(request.form.get("zone_id"))
    seat_number = request.form.get("seat_number", "").strip().upper()
    specs = request.form.get("specs", "").strip()
    hourly_rate = Decimal(request.form.get("hourly_rate", "3.50"))
    status = request.form.get("status", "Available")

    zone = fetch_one("SELECT club_id FROM zones WHERE zone_id = %s", (zone_id,))
    if not zone or not seat_number or not specs or hourly_rate <= 0:
        flash("Please provide valid PC seat details and a positive hourly rate.", "danger")
        return redirect(url_for("clubs_pcs"))

    try:
        execute_write(
            """
            INSERT INTO pcs (club_id, zone_id, seat_number, specs, hourly_rate, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (zone["club_id"], zone_id, seat_number, specs, hourly_rate, status),
        )
        flash(f"PC workstation '{seat_number}' added successfully.", "success")
    except pymysql.IntegrityError:
        flash(f"Seat '{seat_number}' already exists in this club.", "danger")

    return redirect(url_for("clubs_pcs"))


@app.route("/pcs/<int:pc_id>/update", methods=["POST"])
def update_pc(pc_id: int):
    """Update a PC's seat number, hardware specs, hourly rate, and status."""
    seat_number = request.form.get("seat_number", "").strip().upper()
    specs = request.form.get("specs", "").strip()
    hourly_rate = Decimal(request.form.get("hourly_rate", "3.50"))
    status = request.form.get("status", "Available")

    if not seat_number or not specs or hourly_rate <= 0:
        flash("Invalid PC update parameters.", "danger")
        return redirect(url_for("clubs_pcs"))

    try:
        execute_write(
            """
            UPDATE pcs
            SET seat_number = %s, specs = %s, hourly_rate = %s, status = %s
            WHERE pc_id = %s
            """,
            (seat_number, specs, hourly_rate, status, pc_id),
        )
        flash(f"PC '{seat_number}' updated successfully.", "success")
    except pymysql.IntegrityError:
        flash(f"Seat number '{seat_number}' conflicts with another seat in the same club.", "danger")

    return redirect(url_for("clubs_pcs"))


@app.route("/pcs/<int:pc_id>/delete", methods=["POST"])
def delete_pc(pc_id: int):
    """Delete a PC seat if no bookings reference it."""
    try:
        execute_write("DELETE FROM pcs WHERE pc_id = %s", (pc_id,))
        flash("PC workstation deleted successfully.", "success")
    except pymysql.IntegrityError:
        flash("Cannot delete PC with booking history. Delete linked bookings first.", "danger")
    return redirect(url_for("clubs_pcs"))


# =============================================================================
# 3. CUSTOMERS — Full CRUD
# =============================================================================

@app.route("/customers")
def customers():
    """List all registered customers with booking counts and spending totals."""
    search = request.args.get("q", "").strip()
    tier = request.args.get("tier", "").strip()

    sql = """
        SELECT
            cu.*,
            COUNT(b.booking_id) AS total_bookings,
            COALESCE(
                SUM(CASE WHEN b.status IN ('Active', 'Completed') THEN b.total_price ELSE 0 END),
                0
            ) AS total_spent
        FROM customers cu
        LEFT JOIN bookings b ON b.customer_id = cu.customer_id
        WHERE 1 = 1
    """
    params = []
    if search:
        sql += " AND (cu.full_name LIKE %s OR cu.phone LIKE %s OR cu.email LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if tier in ("Regular", "Silver", "Gold", "VIP"):
        sql += " AND cu.membership_tier = %s"
        params.append(tier)

    sql += " GROUP BY cu.customer_id ORDER BY cu.customer_id DESC"
    customer_rows = fetch_all(sql, tuple(params))

    return render_template(
        "customers.html",
        active_page="customers",
        customers=customer_rows,
        search=search,
        tier=tier,
    )


@app.route("/customers/create", methods=["POST"])
def create_customer():
    """Create a new customer profile in MySQL."""
    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip() or None
    membership_tier = request.form.get("membership_tier", "Regular")

    if not full_name or not phone:
        flash("Customer full name and phone number are required.", "danger")
        return redirect(url_for("customers"))

    try:
        execute_write(
            """
            INSERT INTO customers (full_name, phone, email, membership_tier, is_active)
            VALUES (%s, %s, %s, %s, 1)
            """,
            (full_name, phone, email, membership_tier),
        )
        flash(f"Customer '{full_name}' registered successfully.", "success")
    except pymysql.IntegrityError:
        flash("A customer with this phone number or email already exists.", "danger")

    return redirect(url_for("customers"))


@app.route("/customers/<int:customer_id>/update", methods=["POST"])
def update_customer(customer_id: int):
    """Update an existing customer's profile and membership tier."""
    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip() or None
    membership_tier = request.form.get("membership_tier", "Regular")

    if not full_name or not phone:
        flash("Full name and phone number cannot be empty.", "danger")
        return redirect(url_for("customers"))

    try:
        execute_write(
            """
            UPDATE customers
            SET full_name = %s, phone = %s, email = %s, membership_tier = %s
            WHERE customer_id = %s
            """,
            (full_name, phone, email, membership_tier, customer_id),
        )
        flash(f"Customer '{full_name}' updated successfully.", "success")
    except pymysql.IntegrityError:
        flash("Phone number or email is already registered to another customer.", "danger")

    return redirect(url_for("customers"))


@app.route("/customers/<int:customer_id>/delete", methods=["POST"])
def delete_customer(customer_id: int):
    """Delete a customer if they have no linked booking records."""
    try:
        execute_write("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
        flash("Customer deleted successfully.", "success")
    except pymysql.IntegrityError:
        flash("Cannot delete customer with existing bookings. Delete their bookings first.", "danger")
    return redirect(url_for("customers"))


# =============================================================================
# 4. BOOKINGS — Core Transactional CRUD Module
# =============================================================================

@app.route("/bookings")
def bookings():
    """List all bookings with search and status filtering."""
    search = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "").strip()

    sql = """
        SELECT
            b.booking_id,
            b.booking_code,
            b.customer_id,
            b.club_id,
            b.pc_id,
            cu.full_name AS customer_name,
            cu.phone     AS customer_phone,
            cl.name      AS club_name,
            p.seat_number,
            z.zone_type,
            b.start_time,
            b.end_time,
            b.duration_hours,
            b.hourly_rate_snapshot,
            b.total_price,
            b.status,
            b.notes
        FROM bookings b
        JOIN customers cu ON cu.customer_id = b.customer_id
        JOIN clubs cl     ON cl.club_id = b.club_id
        JOIN pcs p        ON p.pc_id = b.pc_id
        JOIN zones z      ON z.zone_id = p.zone_id
        WHERE 1 = 1
    """
    params = []
    if search:
        sql += " AND (b.booking_code LIKE %s OR cu.full_name LIKE %s OR cl.name LIKE %s OR p.seat_number LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like, like])
    if status_filter in ("Active", "Completed", "Cancelled"):
        sql += " AND b.status = %s"
        params.append(status_filter)

    sql += " ORDER BY b.booking_id DESC"
    booking_rows = fetch_all(sql, tuple(params))

    counts = fetch_one(
        """
        SELECT
            COUNT(*) AS all_count,
            SUM(CASE WHEN status = 'Active'    THEN 1 ELSE 0 END) AS active_count,
            SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed_count,
            SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_count
        FROM bookings
        """
    )

    return render_template(
        "bookings.html",
        active_page="bookings",
        bookings=booking_rows,
        counts=counts,
        search=search,
        status_filter=status_filter,
    )


@app.route("/bookings/new")
def new_booking():
    """Render the dedicated Create Booking form with automatic price calculation."""
    customers_list = fetch_all(
        "SELECT customer_id, full_name, phone, membership_tier FROM customers WHERE is_active = 1 ORDER BY full_name ASC"
    )
    clubs_list = fetch_all(
        "SELECT club_id, name, city FROM clubs WHERE is_active = 1 ORDER BY club_id ASC"
    )
    pcs_list = fetch_all(
        """
        SELECT
            p.pc_id,
            p.club_id,
            p.seat_number,
            p.specs,
            p.hourly_rate,
            p.status,
            z.name AS zone_name,
            z.zone_type,
            c.name AS club_name
        FROM pcs p
        JOIN zones z ON z.zone_id = p.zone_id
        JOIN clubs c ON c.club_id = p.club_id
        WHERE p.status != 'Maintenance'
        ORDER BY p.club_id ASC, p.seat_number ASC
        """
    )
    default_start = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    return render_template(
        "create_booking.html",
        active_page="new_booking",
        customers=customers_list,
        clubs=clubs_list,
        pcs=pcs_list,
        default_start=default_start.strftime("%Y-%m-%dT%H:%M"),
    )


@app.route("/bookings/create", methods=["POST"])
def create_booking():
    """Validate availability, auto-calculate total price, and insert booking into MySQL."""
    customer_id = int(request.form.get("customer_id"))
    pc_id = int(request.form.get("pc_id"))
    start_str = request.form.get("start_time", "").strip()
    duration_hours = Decimal(request.form.get("duration_hours", "2"))
    notes = request.form.get("notes", "").strip() or None

    if duration_hours <= 0 or duration_hours > 24:
        flash("Booking duration must be between 0.5 and 24 hours.", "danger")
        return redirect(url_for("new_booking"))

    try:
        start_dt = datetime.fromisoformat(start_str)
    except ValueError:
        flash("Invalid start date and time format.", "danger")
        return redirect(url_for("new_booking"))

    end_dt = start_dt + timedelta(hours=float(duration_hours))

    pc = fetch_one("SELECT pc_id, club_id, seat_number, hourly_rate, status FROM pcs WHERE pc_id = %s", (pc_id,))
    if not pc:
        flash("Selected PC workstation was not found.", "danger")
        return redirect(url_for("new_booking"))
    if pc["status"] == "Maintenance":
        flash(f"PC '{pc['seat_number']}' is currently under maintenance.", "danger")
        return redirect(url_for("new_booking"))

    # Prevent double booking: check overlapping Active reservations on the same PC
    overlap = fetch_one(
        """
        SELECT booking_code
        FROM bookings
        WHERE pc_id = %s
          AND status = 'Active'
          AND start_time < %s
          AND end_time > %s
        LIMIT 1
        """,
        (pc_id, end_dt, start_dt),
    )
    if overlap:
        flash(
            f"Time slot conflict: {pc['seat_number']} is already reserved under {overlap['booking_code']}.",
            "danger",
        )
        return redirect(url_for("new_booking"))

    hourly_rate = Decimal(str(pc["hourly_rate"]))
    total_price = (hourly_rate * duration_hours).quantize(Decimal("0.01"))
    booking_code = generate_booking_code()

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO bookings (
                booking_code, customer_id, club_id, pc_id,
                start_time, end_time, duration_hours, hourly_rate_snapshot,
                total_price, status, notes
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Active', %s)
            """,
            (
                booking_code,
                customer_id,
                pc["club_id"],
                pc_id,
                start_dt,
                end_dt,
                duration_hours,
                hourly_rate,
                total_price,
                notes,
            ),
        )
        sync_pc_status(cursor, pc_id)

    flash(
        f"Booking {booking_code} confirmed for {pc['seat_number']} (${total_price:.2f}).",
        "success",
    )
    return redirect(url_for("bookings"))


@app.route("/bookings/<int:booking_id>/status", methods=["POST"])
def update_booking_status(booking_id: int):
    """Update a booking's status (Active / Completed / Cancelled) and sync seat availability."""
    new_status = request.form.get("status", "").strip()
    if new_status not in ("Active", "Completed", "Cancelled"):
        flash("Invalid booking status.", "danger")
        return redirect(url_for("bookings"))

    booking = fetch_one("SELECT booking_code, pc_id FROM bookings WHERE booking_id = %s", (booking_id,))
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings"))

    with db_cursor(commit=True) as cursor:
        cursor.execute(
            "UPDATE bookings SET status = %s WHERE booking_id = %s",
            (new_status, booking_id),
        )
        sync_pc_status(cursor, booking["pc_id"])

    flash(f"Booking {booking['booking_code']} marked as {new_status}.", "success")
    return redirect(url_for("bookings"))


@app.route("/bookings/<int:booking_id>/delete", methods=["POST"])
def delete_booking(booking_id: int):
    """Delete a booking record from MySQL and refresh the PC's status."""
    booking = fetch_one("SELECT booking_code, pc_id FROM bookings WHERE booking_id = %s", (booking_id,))
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings"))

    with db_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
        sync_pc_status(cursor, booking["pc_id"])

    flash(f"Booking {booking['booking_code']} permanently deleted.", "success")
    return redirect(url_for("bookings"))


# =============================================================================
# 5. HEALTH & JSON DIAGNOSTICS ENDPOINT
# =============================================================================

@app.route("/api/health")
def api_health():
    """Verify live MySQL connectivity and return row counts."""
    row = fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM clubs)     AS clubs,
            (SELECT COUNT(*) FROM zones)     AS zones,
            (SELECT COUNT(*) FROM pcs)       AS pcs,
            (SELECT COUNT(*) FROM customers) AS customers,
            (SELECT COUNT(*) FROM bookings)  AS bookings
        """
    )
    return jsonify({"status": "ok", "database": "flexora_db", "counts": row})


if __name__ == "__main__":
    from init_db import ensure_database_initialized

    try:
        created = ensure_database_initialized()
        if created:
            print("Initialized database 'flexora_db' with schema.sql and seed.sql.")
    except pymysql.Error as exc:
        print(f"\n[MySQL Connection Error] {exc}")
        print("Tip: Start your local MySQL / XAMPP server and run 'python run.py' (or 'start.bat') for guided setup.\n")
        raise SystemExit(1)

    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5050"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)
