CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    image_path TEXT,
    bus_stop TEXT,
    contact_number TEXT,
    parent_contact TEXT,
    qr_code_path TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    date TEXT NOT NULL,
    status TEXT DEFAULT 'Not Confirmed',  -- Present, Absent, Not Confirmed, Pre-Confirmed
    time TEXT,
    confirmation_time TEXT,  -- When the status was confirmed
    confirmation_type TEXT,  -- How it was confirmed (App, Driver, QR scan)
    notes TEXT,
    FOREIGN KEY (student_id) REFERENCES students (id)
);

CREATE TABLE IF NOT EXISTS bus_stops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    order_num INTEGER,  -- Order in the route
    estimated_time TEXT  -- Estimated arrival time
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    type TEXT,  -- reminder, alert, etc.
    message TEXT,
    date TEXT,
    status TEXT DEFAULT 'pending',  -- pending, sent, failed
    FOREIGN KEY (student_id) REFERENCES students (id)
);

CREATE TABLE IF NOT EXISTS attendance_confirmations (
    id INTEGER PRIMARY KEY,
    student_id INTEGER,
    date TEXT,
    will_attend INTEGER,
    reason TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id)
);