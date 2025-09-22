import sqlite3

conn = sqlite3.connect("employee_tracker.db")
cursor = conn.cursor()

# Employees table
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    start_date TEXT,
    end_date TEXT,
    wage_rate REAL,
    invoice_rate REAL
)
""")

# Jobs table
cursor.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT,
    job_name TEXT
)
""")

# Work logs table
cursor.execute("""
CREATE TABLE IF NOT EXISTS work_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    job_id INTEGER,
    date TEXT,
    start_time TEXT,
    end_time TEXT,
    break_minutes INTEGER,
    hours_worked REAL,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (job_id) REFERENCES jobs(id)
)
""")

conn.commit()
conn.close()
print("✅ Database setup complete.")
