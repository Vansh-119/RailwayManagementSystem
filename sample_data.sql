-- ============================================================
-- Railway Management System — Sample Data
-- ============================================================
-- Run after schema.sql to populate sample trains and a test
-- passenger account.
-- ============================================================

USE railway_management;

-- ── Sample Passenger Account ─────────────────────────────────
-- Username: john_doe   Password: pass1234

INSERT IGNORE INTO users (username, password, full_name, email, phone, role)
VALUES (
    'john_doe',
    'd404559f602eab6fd602ac7680dacbfaadd13630335e951f097af3900e9de176b',
    'John Doe',
    'john@example.com',
    '9876543210',
    'passenger'
);

-- ── Sample Trains ────────────────────────────────────────────

INSERT INTO trains (train_number, train_name, source, destination,
                    departure_time, arrival_time, total_seats,
                    available_seats, fare, train_status)
VALUES
    ('12301', 'Rajdhani Express',     'New Delhi',  'Kolkata',    '16:55', '10:00', 500, 500, 1850.00, 'active'),
    ('12951', 'Mumbai Rajdhani',      'New Delhi',  'Mumbai',     '16:35', '08:35', 450, 450, 2100.00, 'active'),
    ('12627', 'Karnataka Express',    'New Delhi',  'Bangalore',  '21:15', '06:40', 600, 600, 1650.00, 'active'),
    ('12002', 'Shatabdi Express',     'New Delhi',  'Lucknow',    '06:10', '12:40', 350, 350,  985.00, 'active'),
    ('12259', 'Duronto Express',      'Mumbai',     'New Delhi',  '23:05', '16:20', 400, 400, 2250.00, 'active'),
    ('12839', 'Chennai Mail',         'Mumbai',     'Chennai',    '21:40', '05:30', 550, 550, 1450.00, 'active'),
    ('12621', 'Tamil Nadu Express',   'New Delhi',  'Chennai',    '22:30', '07:10', 500, 500, 1750.00, 'active'),
    ('12431', 'Trivandrum Rajdhani',  'New Delhi',  'Trivandrum', '10:55', '05:15', 400, 400, 2850.00, 'active'),
    ('12049', 'Gatimaan Express',     'New Delhi',  'Agra',       '08:10', '09:50', 300, 300,  750.00, 'active'),
    ('22691', 'Bangalore Rajdhani',   'New Delhi',  'Bangalore',  '20:50', '06:40', 450, 450, 2450.00, 'active')
ON DUPLICATE KEY UPDATE train_name = VALUES(train_name);

-- ── Sample Bookings ──────────────────────────────────────────

INSERT INTO bookings (pnr_number, user_id, train_id, num_seats,
                      booking_date, travel_date, status, total_fare)
SELECT 'PNR26061710001', u.user_id, t.train_id, 2,
       CURDATE(), DATE_ADD(CURDATE(), INTERVAL 7 DAY), 'confirmed', 3700.00
FROM users u, trains t
WHERE u.username = 'john_doe' AND t.train_number = '12301'
ON DUPLICATE KEY UPDATE status = VALUES(status);

INSERT INTO bookings (pnr_number, user_id, train_id, num_seats,
                      booking_date, travel_date, status, total_fare)
SELECT 'PNR26061710002', u.user_id, t.train_id, 1,
       CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'confirmed', 2100.00
FROM users u, trains t
WHERE u.username = 'john_doe' AND t.train_number = '12951'
ON DUPLICATE KEY UPDATE status = VALUES(status);

-- After inserting bookings, update available seats
UPDATE trains SET available_seats = available_seats - 2 WHERE train_number = '12301' AND available_seats >= 2;
UPDATE trains SET available_seats = available_seats - 1 WHERE train_number = '12951' AND available_seats >= 1;
