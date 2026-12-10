-- ============================================================================
-- Flexora — Realistic English Seed Data for MySQL 8.0
-- ============================================================================

USE flexora_db;

-- ----------------------------------------------------------------------------
-- 1. Seed Gaming Clubs
-- ----------------------------------------------------------------------------
INSERT INTO clubs (name, city, address, phone, opens_at, closes_at, is_active) VALUES
('Flexora Central Arena', 'Tashkent', '42 Amir Temur Avenue, Yunusabad District', '+998901100001', '09:00:00', '23:59:00', 1),
('Flexora Cyber Hub',     'Tashkent', '18 Bunyodkor Street, Chilonzor District',  '+998901100002', '10:00:00', '23:59:00', 1),
('Flexora Pro Lounge',    'Samarkand','75 University Boulevard, Central District','+998901100003', '09:00:00', '23:00:00', 1);

-- ----------------------------------------------------------------------------
-- 2. Seed Gaming Zones (Tariffs & Shared Hardware Profiles)
-- ----------------------------------------------------------------------------
INSERT INTO zones (club_id, name, zone_type, price_per_hour, gpu, cpu, ram_gb, monitor_hz) VALUES
(1, 'Standard Arena', 'Standard', 3.50, 'RTX 4060 Ti 8GB', 'Intel Core i5-14600K', 32, 240),
(1, 'VIP Lounge',     'VIP',      6.00, 'RTX 4080 Super',  'Intel Core i7-14700K', 64, 360),
(1, 'Pro Bootcamp',   'Bootcamp', 8.00, 'RTX 4090 24GB',   'AMD Ryzen 9 7950X3D',  64, 360),
(2, 'Main Hall',      'Standard', 3.00, 'RTX 4060 8GB',    'Intel Core i5-13600K', 32, 165),
(2, 'VIP Suite',      'VIP',      5.50, 'RTX 4070 Ti',     'Intel Core i7-14700K', 32, 240),
(3, 'Esports Hall',   'Standard', 2.80, 'RTX 4060 8GB',    'AMD Ryzen 5 7600X',    32, 240),
(3, 'Executive VIP',  'VIP',      5.00, 'RTX 4070 Super',  'AMD Ryzen 7 7800X3D',  32, 280);

-- ----------------------------------------------------------------------------
-- 3. Seed Gaming PCs (Seats)
-- ----------------------------------------------------------------------------
INSERT INTO pcs (club_id, zone_id, seat_number, specs, hourly_rate, status) VALUES
-- Flexora Central Arena (club_id = 1)
(1, 1, 'PC-01',  'RTX 4060 Ti / i5-14600K / 32GB / 240Hz', 3.50, 'Occupied'),
(1, 1, 'PC-02',  'RTX 4060 Ti / i5-14600K / 32GB / 240Hz', 3.50, 'Available'),
(1, 1, 'PC-03',  'RTX 4060 Ti / i5-14600K / 32GB / 240Hz', 3.50, 'Available'),
(1, 1, 'PC-04',  'RTX 4060 Ti / i5-14600K / 32GB / 240Hz', 3.50, 'Maintenance'),
(1, 2, 'VIP-01', 'RTX 4080 Super / i7-14700K / 64GB / 360Hz', 6.00, 'Occupied'),
(1, 2, 'VIP-02', 'RTX 4080 Super / i7-14700K / 64GB / 360Hz', 6.00, 'Available'),
(1, 3, 'PRO-01', 'RTX 4090 / Ryzen 9 7950X3D / 64GB / 360Hz', 8.00, 'Available'),
-- Flexora Cyber Hub (club_id = 2)
(2, 4, 'PC-01',  'RTX 4060 / i5-13600K / 32GB / 165Hz', 3.00, 'Occupied'),
(2, 4, 'PC-02',  'RTX 4060 / i5-13600K / 32GB / 165Hz', 3.00, 'Available'),
(2, 5, 'VIP-01', 'RTX 4070 Ti / i7-14700K / 32GB / 240Hz', 5.50, 'Available'),
(2, 5, 'VIP-02', 'RTX 4070 Ti / i7-14700K / 32GB / 240Hz', 5.50, 'Available'),
-- Flexora Pro Lounge (club_id = 3)
(3, 6, 'PC-01',  'RTX 4060 / Ryzen 5 7600X / 32GB / 240Hz', 2.80, 'Available'),
(3, 7, 'VIP-01', 'RTX 4070 Super / Ryzen 7 7800X3D / 32GB / 280Hz', 5.00, 'Occupied'),
(3, 7, 'VIP-02', 'RTX 4070 Super / Ryzen 7 7800X3D / 32GB / 280Hz', 5.00, 'Available');

-- ----------------------------------------------------------------------------
-- 4. Seed Customers
-- ----------------------------------------------------------------------------
INSERT INTO customers (full_name, phone, email, membership_tier, is_active) VALUES
('Daniel Mercer',   '+998901234501', 'daniel.mercer@flexora.gg',   'VIP',     1),
('Sophia Lin',      '+998901234502', 'sophia.lin@flexora.gg',      'Gold',    1),
('Marcus Bennett',  '+998901234503', 'marcus.bennett@flexora.gg',  'Silver',  1),
('Elena Rostova',   '+998901234504', 'elena.rostova@flexora.gg',   'Gold',    1),
('Liam Patel',      '+998901234505', 'liam.patel@flexora.gg',      'Regular', 1),
('Noah Kim',        '+998901234506', 'noah.kim@flexora.gg',        'VIP',     1),
('Chloe Anderson',  '+998901234507', 'chloe.anderson@flexora.gg',  'Silver',  1),
('Ethan Morales',   '+998901234508', 'ethan.morales@flexora.gg',   'Regular', 1);

-- ----------------------------------------------------------------------------
-- 5. Seed Bookings (Active, Completed, and Cancelled)
-- ----------------------------------------------------------------------------
INSERT INTO bookings (
    booking_code, customer_id, club_id, pc_id,
    start_time, end_time, duration_hours, hourly_rate_snapshot, total_price,
    status, notes
) VALUES
('FLX-1001', 1, 1, 5, '2026-12-10 14:00:00', '2026-12-10 17:00:00', 3.00, 6.00, 18.00, 'Active',    'VIP scrim session with headset'),
('FLX-1002', 2, 1, 1, '2026-12-10 15:00:00', '2026-12-10 18:00:00', 3.00, 3.50, 10.50, 'Active',    'Ranked tournament warm-up'),
('FLX-1003', 3, 2, 8, '2026-12-10 16:00:00', '2026-12-10 18:00:00', 2.00, 3.00,  6.00, 'Active',    'Standard evening booking'),
('FLX-1004', 6, 3, 13,'2026-12-10 17:00:00', '2026-12-10 21:00:00', 4.00, 5.00, 20.00, 'Active',    'VIP extended streaming slot'),
('FLX-1005', 4, 1, 7, '2026-12-09 18:00:00', '2026-12-09 22:00:00', 4.00, 8.00, 32.00, 'Completed', 'Bootcamp practice completed'),
('FLX-1006', 5, 1, 2, '2026-12-09 12:00:00', '2026-12-09 15:00:00', 3.00, 3.50, 10.50, 'Completed', 'Afternoon casual session'),
('FLX-1007', 7, 2, 10,'2026-12-09 19:00:00', '2026-12-09 22:00:00', 3.00, 5.50, 16.50, 'Completed', 'VIP suite settled at club'),
('FLX-1008', 8, 3, 12,'2026-12-08 15:00:00', '2026-12-08 17:00:00', 2.00, 2.80,  5.60, 'Completed', 'Walk-in reservation'),
('FLX-1009', 1, 1, 6, '2026-12-08 20:00:00', '2026-12-08 23:00:00', 3.00, 6.00, 18.00, 'Completed', 'VIP lounge late session'),
('FLX-1010', 3, 2, 9, '2026-12-10 11:00:00', '2026-12-10 13:00:00', 2.00, 3.00,  6.00, 'Cancelled', 'Customer rescheduled to afternoon');
