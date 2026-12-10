"""
Flexora — Automated End-to-End CRUD Test Suite (Python + MySQL)
Verifies Create, Read, Update, and Delete operations across all core modules:
Clubs, PCs (Seats), Customers, Bookings, double-booking prevention, and dashboard KPIs.
"""

import unittest
from datetime import datetime, timedelta
from app import app
from db import fetch_one


class FlexoraCrudTestCase(unittest.TestCase):
    """Test all CRUD operations through Flask routes against live MySQL flexora_db."""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_01_database_health_and_dashboard_read(self):
        """TC-01 (READ): Verify MySQL connectivity and Dashboard KPI rendering."""
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "ok")
        self.assertGreaterEqual(data["counts"]["clubs"], 3)
        self.assertGreaterEqual(data["counts"]["pcs"], 14)
        self.assertGreaterEqual(data["counts"]["customers"], 8)
        self.assertGreaterEqual(data["counts"]["bookings"], 10)

        dash = self.client.get("/")
        self.assertEqual(dash.status_code, 200)
        self.assertIn(b"Operations Dashboard", dash.data)
        self.assertIn(b"Total Revenue", dash.data)

    def test_02_club_full_crud(self):
        """TC-02 (CRUD): Create, Read, Update, and Delete a Gaming Club in MySQL."""
        # CREATE
        resp = self.client.post(
            "/clubs/create",
            data={
                "name": "Flexora QA Test Club",
                "city": "Bukhara",
                "address": "10 Test Street",
                "phone": "+998909990001",
                "opens_at": "09:00",
                "closes_at": "23:00",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        club = fetch_one("SELECT * FROM clubs WHERE name = %s", ("Flexora QA Test Club",))
        self.assertIsNotNone(club)
        club_id = club["club_id"]

        # READ
        page = self.client.get("/clubs")
        self.assertIn(b"Flexora QA Test Club", page.data)

        # UPDATE
        resp_upd = self.client.post(
            f"/clubs/{club_id}/update",
            data={
                "name": "Flexora QA Club Updated",
                "city": "Bukhara",
                "address": "25 Updated Avenue",
                "phone": "+998909990002",
                "opens_at": "10:00",
                "closes_at": "23:30",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp_upd.status_code, 200)
        updated = fetch_one("SELECT * FROM clubs WHERE club_id = %s", (club_id,))
        self.assertEqual(updated["name"], "Flexora QA Club Updated")
        self.assertEqual(updated["address"], "25 Updated Avenue")

        # DELETE
        resp_del = self.client.post(f"/clubs/{club_id}/delete", follow_redirects=True)
        self.assertEqual(resp_del.status_code, 200)
        deleted = fetch_one("SELECT * FROM clubs WHERE club_id = %s", (club_id,))
        self.assertIsNone(deleted)

    def test_03_pc_seat_full_crud(self):
        """TC-03 (CRUD): Create, Read, Update (specs, rate, status), and Delete a PC Seat."""
        zone = fetch_one("SELECT zone_id, club_id FROM zones ORDER BY zone_id ASC LIMIT 1")
        self.assertIsNotNone(zone)

        # CREATE
        resp = self.client.post(
            "/pcs/create",
            data={
                "zone_id": zone["zone_id"],
                "seat_number": "QA-99",
                "specs": "RTX 4070 / i7-14700K / 32GB / 240Hz",
                "hourly_rate": "4.50",
                "status": "Available",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        pc = fetch_one(
            "SELECT * FROM pcs WHERE club_id = %s AND seat_number = %s",
            (zone["club_id"], "QA-99"),
        )
        self.assertIsNotNone(pc)
        pc_id = pc["pc_id"]

        # UPDATE (status, tariff, hardware specs)
        resp_upd = self.client.post(
            f"/pcs/{pc_id}/update",
            data={
                "seat_number": "QA-99",
                "specs": "RTX 4080 Super / i9-14900K / 64GB / 360Hz",
                "hourly_rate": "7.25",
                "status": "Maintenance",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp_upd.status_code, 200)
        updated = fetch_one("SELECT * FROM pcs WHERE pc_id = %s", (pc_id,))
        self.assertEqual(float(updated["hourly_rate"]), 7.25)
        self.assertEqual(updated["status"], "Maintenance")
        self.assertIn("RTX 4080 Super", updated["specs"])

        # DELETE
        resp_del = self.client.post(f"/pcs/{pc_id}/delete", follow_redirects=True)
        self.assertEqual(resp_del.status_code, 200)
        self.assertIsNone(fetch_one("SELECT * FROM pcs WHERE pc_id = %s", (pc_id,)))

    def test_04_customer_full_crud(self):
        """TC-04 (CRUD): Create, Read (with search), Update, and Delete a Customer."""
        # CREATE
        resp = self.client.post(
            "/customers/create",
            data={
                "full_name": "Jordan Blake",
                "phone": "+998909998877",
                "email": "jordan.blake@flexora.gg",
                "membership_tier": "Silver",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        cust = fetch_one("SELECT * FROM customers WHERE phone = %s", ("+998909998877",))
        self.assertIsNotNone(cust)
        customer_id = cust["customer_id"]

        # READ + SEARCH
        search_resp = self.client.get("/customers?q=Jordan")
        self.assertEqual(search_resp.status_code, 200)
        self.assertIn(b"Jordan Blake", search_resp.data)

        # UPDATE
        resp_upd = self.client.post(
            f"/customers/{customer_id}/update",
            data={
                "full_name": "Jordan Blake Pro",
                "phone": "+998909998877",
                "email": "jordan.pro@flexora.gg",
                "membership_tier": "VIP",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp_upd.status_code, 200)
        updated = fetch_one("SELECT * FROM customers WHERE customer_id = %s", (customer_id,))
        self.assertEqual(updated["full_name"], "Jordan Blake Pro")
        self.assertEqual(updated["membership_tier"], "VIP")

        # DELETE
        resp_del = self.client.post(f"/customers/{customer_id}/delete", follow_redirects=True)
        self.assertEqual(resp_del.status_code, 200)
        self.assertIsNone(fetch_one("SELECT * FROM customers WHERE customer_id = %s", (customer_id,)))

    def test_05_booking_crud_price_calc_conflict_and_status_sync(self):
        """TC-05 & TC-06 (CRUD + Business Logic): Create Booking, Auto-Calculate Price, Reject Overlap, Update Status, Delete."""
        customer = fetch_one("SELECT customer_id FROM customers ORDER BY customer_id ASC LIMIT 1")
        pc = fetch_one("SELECT pc_id, hourly_rate FROM pcs WHERE status = 'Available' ORDER BY pc_id ASC LIMIT 1")
        self.assertIsNotNone(customer)
        self.assertIsNotNone(pc)

        start_dt = (datetime.now() + timedelta(days=5)).replace(hour=14, minute=0, second=0, microsecond=0)
        start_str = start_dt.strftime("%Y-%m-%dT%H:%M")

        # CREATE booking (3 hours)
        resp = self.client.post(
            "/bookings/create",
            data={
                "customer_id": customer["customer_id"],
                "pc_id": pc["pc_id"],
                "start_time": start_str,
                "duration_hours": "3",
                "notes": "Automated CRUD test reservation",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)

        booking = fetch_one(
            "SELECT * FROM bookings WHERE notes = %s ORDER BY booking_id DESC LIMIT 1",
            ("Automated CRUD test reservation",),
        )
        self.assertIsNotNone(booking)
        booking_id = booking["booking_id"]
        expected_total = round(float(pc["hourly_rate"]) * 3.0, 2)
        self.assertAlmostEqual(float(booking["total_price"]), expected_total, places=2)
        self.assertEqual(booking["status"], "Active")

        # Verify PC became Occupied
        pc_after_create = fetch_one("SELECT status FROM pcs WHERE pc_id = %s", (pc["pc_id"],))
        self.assertEqual(pc_after_create["status"], "Occupied")

        # CONFLICT CHECK: overlapping Active booking on the same PC must be rejected
        overlap_resp = self.client.post(
            "/bookings/create",
            data={
                "customer_id": customer["customer_id"],
                "pc_id": pc["pc_id"],
                "start_time": (start_dt + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M"),
                "duration_hours": "2",
                "notes": "Should be rejected overlap",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Time slot conflict", overlap_resp.data)
        self.assertIsNone(
            fetch_one("SELECT * FROM bookings WHERE notes = %s", ("Should be rejected overlap",))
        )

        # READ with search & status filter
        list_resp = self.client.get(f"/bookings?status=Active&q={booking['booking_code']}")
        self.assertEqual(list_resp.status_code, 200)
        self.assertIn(booking["booking_code"].encode(), list_resp.data)

        # UPDATE status -> Completed (should also release PC back to Available)
        upd_resp = self.client.post(
            f"/bookings/{booking_id}/status",
            data={"status": "Completed"},
            follow_redirects=True,
        )
        self.assertEqual(upd_resp.status_code, 200)
        updated_booking = fetch_one("SELECT status FROM bookings WHERE booking_id = %s", (booking_id,))
        self.assertEqual(updated_booking["status"], "Completed")

        pc_after_complete = fetch_one("SELECT status FROM pcs WHERE pc_id = %s", (pc["pc_id"],))
        self.assertEqual(pc_after_complete["status"], "Available")

        # DELETE booking
        del_resp = self.client.post(f"/bookings/{booking_id}/delete", follow_redirects=True)
        self.assertEqual(del_resp.status_code, 200)
        self.assertIsNone(fetch_one("SELECT * FROM bookings WHERE booking_id = %s", (booking_id,)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
