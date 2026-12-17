"""
Water Purity Tracker - Database & In-Memory Store
Manages SQLite database tables, indexes, user credentials, alerts, readings, and settings.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'water_purity.db')

def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes tables, indexes, and seeds default admin, staff, student accounts and readings."""
    conn = get_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Viewer',
            hostel_block TEXT DEFAULT 'Block A - Boys',
            phone TEXT DEFAULT '+91 98765 43210',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Water Tests / Readings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS water_tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_date TEXT NOT NULL,
            test_time TEXT NOT NULL,
            hostel_block TEXT NOT NULL,
            tank_name TEXT NOT NULL,
            collector_name TEXT NOT NULL,
            ph REAL NOT NULL,
            tds REAL NOT NULL,
            temperature REAL NOT NULL,
            turbidity REAL NOT NULL,
            odor TEXT DEFAULT 'Normal',
            water_color TEXT DEFAULT 'Clear',
            purity_score INTEGER NOT NULL,
            status TEXT NOT NULL,
            recommendation TEXT,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Alerts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_type TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            hostel_block TEXT NOT NULL,
            tank TEXT NOT NULL,
            severity TEXT NOT NULL,
            resolved INTEGER DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Settings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            user_id INTEGER PRIMARY KEY,
            dark_mode INTEGER DEFAULT 0,
            theme TEXT DEFAULT 'ocean',
            notifications INTEGER DEFAULT 1,
            email_alerts INTEGER DEFAULT 1,
            language TEXT DEFAULT 'English'
        )
    ''')

    # Feedback table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            category TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Indexes for Query Optimization
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tests_block ON water_tests(hostel_block)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tests_date ON water_tests(test_date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_resolved ON alerts(resolved)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")

    # Seed Default Users if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO users (username, name, email, password, role, hostel_block, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', [
            ('admin', 'Dr. Rajesh Sharma', 'admin@hostel.edu', 'admin123', 'Admin', 'Central Admin', '+91 98765 11111'),
            ('staff', 'Suresh Verma', 'staff@hostel.edu', 'staff123', 'Lab Staff', 'Block B - Boys', '+91 98765 22222'),
            ('viewer', 'Rahul Verma', 'student@hostel.edu', 'viewer123', 'Viewer', 'Block A - Boys', '+91 98765 33333')
        ])

    # Seed Default Water Tests if empty
    cursor.execute("SELECT COUNT(*) FROM water_tests")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO water_tests (test_date, test_time, hostel_block, tank_name, collector_name, ph, tds, temperature, turbidity, odor, water_color, purity_score, status, recommendation, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', [
            ('2026-08-02', '10:30', 'Block A - Boys', 'Overhead Tank 1', 'Suresh Verma', 7.2, 280.0, 27.0, 1.5, 'Normal', 'Clear', 94, 'SAFE', 'Water Safe - Optimal Drinking Quality', 'Regular daily inspection'),
            ('2026-08-02', '09:15', 'Block B - Girls', 'Underground Sump', 'Ananya Roy', 7.4, 310.0, 26.5, 1.8, 'Normal', 'Clear', 91, 'SAFE', 'Water Safe - Optimal Quality', 'Routine check'),
            ('2026-08-01', '16:45', 'Block C - PG', 'Borewell Tank', 'Ravi Teja', 6.2, 680.0, 31.0, 6.2, 'Earthy', 'Slightly Turbid', 48, 'UNSAFE', 'Calcite Neutralizer & Reverse Osmosis Required', 'High mineral content observed'),
            ('2026-08-01', '11:00', 'Mess Kitchen', 'Filter Tank 2', 'Chef Kumar', 7.1, 240.0, 25.0, 0.8, 'Normal', 'Clear', 98, 'SAFE', 'Water Safe - Premium Quality', 'Kitchen supply verified'),
            ('2026-07-31', '14:20', 'Block D - Main', 'Overhead Tank 3', 'Suresh Verma', 10.2, 1200.0, 42.0, 15.0, 'Chemical', 'Murky', 18, 'UNSAFE', 'Acid Infusion & Multi-Stage Sand/UV Filter', 'Severe contamination alert'),
            ('2026-07-30', '08:30', 'Block A - Boys', 'Overhead Tank 1', 'Suresh Verma', 7.3, 290.0, 26.0, 1.4, 'Normal', 'Clear', 95, 'SAFE', 'Water Safe - No Action Needed', 'Standard testing')
        ])

    # Seed Initial Alerts if empty
    cursor.execute("SELECT COUNT(*) FROM alerts")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO alerts (alert_type, title, message, hostel_block, tank, severity, resolved, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', [
            ('High TDS', 'Critical TDS Level Detected', 'TDS reached 1200 ppm in Overhead Tank 3.', 'Block D - Main', 'Overhead Tank 3', 'High', 0, '2026-07-31 14:20:00'),
            ('Low pH', 'Acidic Water Alert', 'pH dropped to 5.9 in Underground Sump.', 'Block C - PG', 'Underground Sump', 'High', 0, '2026-08-01 16:45:00'),
            ('High Turbidity', 'Turbidity Out of Safe Range', 'Turbidity recorded at 6.5 NTU.', 'Block C - PG', 'Borewell Tank', 'Medium', 1, '2026-07-28 09:15:00'),
            ('High pH', 'Alkaline Spike Warning', 'pH recorded at 8.8 in Overhead Tank 2.', 'Block A - Boys', 'Overhead Tank 2', 'Medium', 1, '2026-07-24 08:45:00')
        ])

    conn.commit()
    conn.close()

def get_all_users():
    conn = get_db()
    users = conn.execute("SELECT * FROM users ORDER BY id ASC").fetchall()
    conn.close()
    return [dict(u) for u in users]

def get_alerts_list():
    conn = get_db()
    alerts = conn.execute("SELECT * FROM alerts ORDER BY timestamp DESC").fetchall()
    conn.close()
    return [dict(a) for a in alerts]

def toggle_alert_status(alert_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET resolved = CASE WHEN resolved = 1 THEN 0 ELSE 1 END WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    return True

def create_alert(alert_type, title, message, hostel_block, tank, severity):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO alerts (alert_type, title, message, hostel_block, tank, severity, resolved)
        VALUES (?, ?, ?, ?, ?, ?, 0)
    ''', (alert_type, title, message, hostel_block, tank, severity))
    conn.commit()
    conn.close()

def save_feedback_entry(name, email, category, message):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO feedback (name, email, category, message)
        VALUES (?, ?, ?, ?)
    ''', (name, email, category, message))
    conn.commit()
    conn.close()

def create_user(username, name, email, password, role='Viewer', hostel_block='Block A - Boys', phone='+91 98765 43210'):
    """Inserts a new user into SQLite database."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO users (username, name, email, password, role, hostel_block, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (username, name, email, password, role, hostel_block, phone))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return True, {'id': user_id, 'username': username, 'name': name, 'email': email, 'role': role, 'hostel_block': hostel_block, 'phone': phone}
    except sqlite3.IntegrityError as e:
        conn.close()
        return False, "Username or Email already exists."
    except Exception as e:
        conn.close()
        return False, str(e)

def update_user_profile(user_id, name, email, phone, hostel_block, role):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users
        SET name = ?, email = ?, phone = ?, hostel_block = ?, role = ?
        WHERE id = ? OR username = ?
    ''', (name, email, phone, hostel_block, role, user_id, str(user_id)))
    conn.commit()
    conn.close()
    return True, "Profile updated successfully."

def delete_user(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True

def delete_water_test(test_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM water_tests WHERE id = ?", (test_id,))
    conn.commit()
    conn.close()
    return True
