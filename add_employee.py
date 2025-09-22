import sqlite3

def add_employee(name, start_date, end_date, wage_rate, invoice_rate):
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO employees (name, start_date, end_date, wage_rate, invoice_rate)
        VALUES (?, ?, ?, ?, ?)
    """, (name, start_date, end_date, wage_rate, invoice_rate))

    conn.commit()
    conn.close()
    print(f"Added employee: {name} with rates starting {start_date}")
