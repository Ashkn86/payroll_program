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
    print(f"\n✅ Added employee: {name} with rates starting {start_date}\n")

def menu():
    print("📋 Employee Entry Menu")
    while True:
        name = input("Enter employee name (or type 'exit' to quit): ")
        if name.lower() == 'exit':
            break

        start_date = input("Start date (YYYY-MM-DD): ")
        end_date = input("End date (or leave blank if current): ")
        if end_date.strip() == "":
            end_date = None

        try:
            wage_rate = float(input("Wage rate (€): "))
            invoice_rate = float(input("Invoice rate (€): "))
        except ValueError:
            print("❌ Invalid number. Try again.\n")
            continue

        add_employee(name, start_date, end_date, wage_rate, invoice_rate)

if __name__ == "__main__":
    menu()
