import sqlite3
from datetime import datetime
import openpyxl

# --- Add Employee ---
def add_employee(name, start_date, end_date, wage_rate, invoice_rate):
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()

    # If adding a new rate, update previous record's end_date
    if end_date is None:
        cursor.execute("""
            SELECT id, start_date FROM employees WHERE name = ? AND end_date IS NULL ORDER BY start_date DESC LIMIT 1
        """, (name,))
        prev = cursor.fetchone()
        if prev:
            prev_id = prev[0]
            from datetime import timedelta
            prev_end = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            cursor.execute("UPDATE employees SET end_date = ? WHERE id = ?", (prev_end, prev_id))

    cursor.execute("""
        INSERT INTO employees (name, start_date, end_date, wage_rate, invoice_rate)
        VALUES (?, ?, ?, ?, ?)
    """, (name, start_date, end_date, wage_rate, invoice_rate))
    conn.commit()
    conn.close()
    print(f"\n✅ Added employee: {name} with rates starting {start_date}\n")

# --- View Employees ---
def view_employees():
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    rows = cursor.fetchall()
    print("\n📋 Employee Records:")
    for row in rows:
        print(f"ID: {row[0]} | Name: {row[1]} | Start: {row[2]} | End: {row[3]} | Wage: €{float(row[4]):.2f} | Invoice: €{float(row[5]):.2f}")
    conn.close()
    print()

def view_current_employees():
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE end_date IS NULL")
    rows = cursor.fetchall()
    print("\n📋 Current Employee Rates:")
    for row in rows:
        print(f"ID: {row[0]} | Name: {row[1]} | Start: {row[2]} | Wage: €{float(row[4]):.2f} | Invoice: €{float(row[5]):.2f}")
    conn.close()
    print()

# --- Add Job ---
def add_job(company, job_name):
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO jobs (company, job_name)
        VALUES (?, ?)
    """, (company, job_name))
    conn.commit()
    conn.close()
    print(f"\n✅ Added job: {job_name} at {company}\n")

# --- Log Work Hours ---
def log_hours(name, company, job_name, date, start, end, break_minutes):
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()

    # Get employee ID
    cursor.execute("""
        SELECT id, name, start_date, end_date, wage_rate, invoice_rate FROM employees
        WHERE name = ? AND (start_date <= ? AND (end_date IS NULL OR end_date >= ?))
    """, (name, date, date))
    emp = cursor.fetchone()
    if not emp:
        print("❌ Employee not found or no rate for this date.")
        # Show all employees for selection
        cursor.execute("SELECT id, name, start_date, end_date FROM employees")
        all_emps = cursor.fetchall()
        if all_emps:
            print("\nSelect an employee from the list:")
            for e in all_emps:
                print(f"ID: {e[0]} | Name: {e[1]} | Start: {e[2]} | End: {e[3]}")
            sel_id = input("Enter Employee ID or type 'new' to add: ")
            if sel_id.lower() == 'new':
                conn.close()
                print("Redirecting to Add Employee...")
                name = input("Employee name: ")
                start_date = input("Start date (YYYY-MM-DD): ")
                end_date = input("End date (or leave blank): ")
                if end_date.strip() == "":
                    end_date = None
                wage_rate = float(input("Wage rate (€): "))
                invoice_rate = float(input("Invoice rate (€): "))
                add_employee(name, start_date, end_date, wage_rate, invoice_rate)
                print("Please retry logging work hours.")
                return
            else:
                try:
                    sel_id = int(sel_id)
                except ValueError:
                    print("Invalid selection. Aborting.")
                    conn.close()
                    return
                cursor.execute("SELECT id FROM employees WHERE id = ?", (sel_id,))
                emp = cursor.fetchone()
                if not emp:
                    print("Employee ID not found. Aborting.")
                    conn.close()
                    return
                employee_id = emp[0]
        else:
            print("No employees found. Please add an employee first.")
            conn.close()
            return
    else:
        employee_id = emp[0]

    # Get job ID, create job if not found
    cursor.execute("""
        SELECT id FROM jobs WHERE company = ? AND job_name = ?
    """, (company, job_name))
    job = cursor.fetchone()
    if not job:
        cursor.execute("""
            INSERT INTO jobs (company, job_name) VALUES (?, ?)
        """, (company, job_name))
        conn.commit()
        cursor.execute("SELECT id FROM jobs WHERE company = ? AND job_name = ?", (company, job_name))
        job = cursor.fetchone()
        print(f"✅ Added job: {job_name} at {company}")
    job_id = job[0]

    # Calculate hours worked
    fmt = "%H:%M"
    start_dt = datetime.strptime(start, fmt)
    end_dt = datetime.strptime(end, fmt)
    total_minutes = (end_dt - start_dt).seconds / 60 - break_minutes
    hours_worked = round(total_minutes / 60, 2)

    # Insert log
    cursor.execute("""
        INSERT INTO work_logs (employee_id, job_id, date, start_time, end_time, break_minutes, hours_worked)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (employee_id, job_id, date, start, end, break_minutes, hours_worked))
    conn.commit()
    conn.close()
    print(f"\n✅ Logged {hours_worked} hrs for {name} on {date}\n")

# --- Invoice Summary ---
def generate_invoice_summary():
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT e.name, j.company, j.job_name, w.date, w.hours_worked,
               e.wage_rate, e.invoice_rate,
               w.hours_worked * e.wage_rate AS wage_total,
               w.hours_worked * e.invoice_rate AS invoice_total
        FROM work_logs w
        JOIN employees e ON w.employee_id = e.id
        JOIN jobs j ON w.job_id = j.id
        ORDER BY w.date
    """)
    rows = cursor.fetchall()
    print("\n🧾 Invoice Summary:")
    for row in rows:
        print(f"{row[0]} | {row[1]} - {row[2]} | {row[3]} | {row[4]} hrs | Wage: €{float(row[7]):.2f} | Invoice: €{float(row[8]):.2f}")
    conn.close()
    print()

# --- Export Invoice to Excel ---
def export_invoice_to_excel(filename="invoice_export.xlsx"):
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT e.name, j.company, j.job_name, w.date, w.start_time, w.end_time, w.hours_worked,
               e.wage_rate, e.invoice_rate,
               w.hours_worked * e.wage_rate AS wage_total,
               w.hours_worked * e.invoice_rate AS invoice_total
        FROM work_logs w
        JOIN employees e ON w.employee_id = e.id
        JOIN jobs j ON w.job_id = j.id
        ORDER BY w.date
    """)
    rows = cursor.fetchall()
    conn.close()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Invoice"
    headers = [
        "Employee Name", "Company", "Job Name", "Date", "Start Time", "End Time", "Total Hours",
        "Wage Rate (€)", "Invoice Rate (€)", "Wage Total (€)", "Invoice Total (€)"
    ]
    ws.append(headers)
    for row in rows:
        formatted_row = list(row)
        # Wage Rate (€), Invoice Rate (€), Wage Total (€), Invoice Total (€) are columns 7, 8, 9, 10 (0-based)
    formatted_row[7] = f"€{float(formatted_row[7]):.2f}"
    formatted_row[8] = f"€{float(formatted_row[8]):.2f}"
    formatted_row[9] = f"€{float(formatted_row[9]):.2f}"
    formatted_row[10] = f"€{float(formatted_row[10]):.2f}"
    ws.append(formatted_row)
    wb.save(filename)
    print(f"\n✅ Invoice exported to {filename}\n")
    
# --- Edit Employee ---    
def edit_employee():
    conn = sqlite3.connect("employee_tracker.db")
    cursor = conn.cursor()

    emp_id = input("Enter the Employee ID to edit: ")

    # Fetch current record
    cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
    emp = cursor.fetchone()

    if not emp:
        print("❌ Employee not found.\n")
        conn.close()
        return

    print(f"\nEditing Employee: {emp[1]}")
    print("Press Enter to keep current value.\n")

    new_name = input(f"Name [{emp[1]}]: ") or emp[1]
    new_start = input(f"Start Date [{emp[2]}]: ") or emp[2]
    raw_end = input(f"End Date [{emp[3]}] (leave blank to clear): ")
    new_end = raw_end if raw_end.strip() != "" else None
    new_wage = input(f"Wage Rate (€) [{emp[4]}]: ") or emp[4]
    new_invoice = input(f"Invoice Rate (€) [{emp[5]}]: ") or emp[5]

    cursor.execute("""
        UPDATE employees
        SET name = ?, start_date = ?, end_date = ?, wage_rate = ?, invoice_rate = ?
        WHERE id = ?
    """, (new_name, new_start, new_end, float(new_wage), float(new_invoice), emp_id))

    conn.commit()
    conn.close()
    print(f"\n✅ Employee ID {emp_id} updated.\n")

# --- Main Menu ---
def menu():
        print("📊 Main Menu")
        print("0. Restart Menu")
        print("1. Add Employee")
        print("2. View Employees")
        print("3. View Current Employee Rates")
    # Removed Add Job option
        print("5. Log Work Hours")
        print("6. Generate Invoice Summary")
        print("7. Edit Employee Record")
        print("8. Export Invoice to Excel")
        print("9. Exit")


        choice = input("Choose an option (0–9): ")

        if choice == "0":
            print("\n🔄 Restarting menu...\n")
        elif choice == "1":
            name = input("Employee name: ")
            start_date = input("Start date (DD/MM/YYYY): ")
            try:
                start_date_obj = datetime.strptime(start_date, "%d/%m/%Y")
                start_date_db = start_date_obj.strftime("%Y-%m-%d")
            except ValueError:
                print("❌ Invalid date format. Please enter as DD/MM/YYYY.\n")
                return
            end_date = input("End date (or leave blank): ")
            if end_date.strip() == "":
                end_date = None
            elif end_date:
                try:
                    end_date_obj = datetime.strptime(end_date, "%d/%m/%Y")
                    end_date = end_date_obj.strftime("%Y-%m-%d")
                except ValueError:
                    print("❌ Invalid end date format. Please enter as DD/MM/YYYY.\n")
                    return
            wage_rate = float(input("Wage rate (€): "))
            invoice_rate = float(input("Invoice rate (€): "))
            add_employee(name, start_date_db, end_date, wage_rate, invoice_rate)
        elif choice == "2":
            view_employees()
        elif choice == "3":
            view_current_employees()
        # Removed Add Job option
        elif choice == "5":
            name = input("Employee name: ")
            company = input("Company name: ")
            job_name = input("Job name: ")
            date = input("Work date (DD/MM/YYYY): ")
            try:
                date_obj = datetime.strptime(date, "%d/%m/%Y")
                date = date_obj.strftime("%Y-%m-%d")
            except ValueError:
                print("❌ Invalid date format. Please enter as DD/MM/YYYY.\n")
                return
            start = input("Start time (HH:MM): ")
            end = input("End time (HH:MM): ")
            while True:
                break_input = input("Break duration (minutes or HH:MM): ")
                try:
                    if ":" in break_input:
                        h, m = map(int, break_input.split(":"))
                        break_minutes = h * 60 + m
                    else:
                        break_minutes = int(break_input)
                    break
                except ValueError:
                    print("❌ Invalid break format. Please enter as minutes (e.g. 30) or HH:MM (e.g. 00:30).\n")
            log_hours(name, company, job_name, date, start, end, break_minutes)
        elif choice == "6":
            generate_invoice_summary()
        elif choice == "7":
            edit_employee()
        elif choice == "8":
            filename = input("Enter Excel filename (or press Enter for 'invoice_export.xlsx'): ")
            if not filename.strip():
                filename = "invoice_export.xlsx"
            export_invoice_to_excel(filename)
        elif choice == "9":
            print("👋 Exiting. Have a great day!")
            return
        else:
            print("❌ Invalid option. Try again.\n")

    
if __name__ == "__main__":
    menu()
