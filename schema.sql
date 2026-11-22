
-- Lily Nail Salon Assistant
-- Database for salon services, appointments, and change requests

CREATE TABLE IF NOT EXISTS services (
    name TEXT PRIMARY KEY,
    price REAL NOT NULL,
    duration_minutes INTEGER NOT NULL
);

INSERT OR IGNORE INTO services (name, price, duration_minutes)
VALUES
    ('manicure', 20.00, 30),
    ('pedicure', 35.00, 45),
    ('acrylic set', 50.00, 60),
    ('gel manicure', 30.00, 45),
    ('nail removal', 15.00, 20);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    service TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    status TEXT NOT NULL
);

INSERT OR IGNORE INTO appointments
(appointment_id, customer, service, appointment_time, status)
VALUES
    ('N100', 'Alex Johnson', 'manicure', '2026-12-01 10:00', 'confirmed'),
    ('N101', 'Sam Lee', 'pedicure', '2026-12-01 11:00', 'confirmed'),
    ('N102', 'Taylor Smith', 'acrylic set', '2026-12-02 13:00', 'confirmed'),
    ('N103', 'Jordan Davis', 'gel manicure', '2026-12-02 15:00', 'pending'),
    ('N104', 'Casey Brown', 'nail removal', '2026-12-03 12:00', 'confirmed');

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id TEXT NOT NULL,
    new_time TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);
