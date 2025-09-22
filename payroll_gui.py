import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import openpyxl

DB = "employee_tracker.db"

class PayrollApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Payroll & Employee Tracker")
        self.geometry("900x600")
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        # Add global Refresh button
        refresh_btn = ttk.Button(self, text="Refresh All", command=self.refresh_all)
        refresh_btn.pack(pady=5)
        self.create_employee_tab()
        self.create_worklog_tab()
        self.create_invoice_tab()
        self.create_export_tab()
        self.refresh_all()

    def refresh_all(self):
        self.refresh_employees()
        self.refresh_worklogs()
        self.refresh_invoice()
        # self.refresh_export()  # Uncomment if export tab has a refresh method

    def create_employee_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Employees")
        # Add Employee Form
        form = ttk.LabelFrame(tab, text="Add/Edit Employee")
        form.pack(fill=tk.X, padx=10, pady=5)
        self.emp_name = tk.StringVar()
        self.emp_start = tk.StringVar()
        self.emp_end = tk.StringVar()
        self.emp_wage = tk.StringVar()
        self.emp_invoice = tk.StringVar()
        ttk.Label(form, text="Name:").grid(row=0, column=0)
        ttk.Entry(form, textvariable=self.emp_name).grid(row=0, column=1)
        ttk.Label(form, text="Start Date (YYYY-MM-DD):").grid(row=0, column=2)
        ttk.Entry(form, textvariable=self.emp_start).grid(row=0, column=3)
        ttk.Label(form, text="End Date (optional):").grid(row=0, column=4)
        ttk.Entry(form, textvariable=self.emp_end).grid(row=0, column=5)
        ttk.Label(form, text="Wage Rate (€):").grid(row=1, column=0)
        ttk.Entry(form, textvariable=self.emp_wage).grid(row=1, column=1)
        ttk.Label(form, text="Invoice Rate (€):").grid(row=1, column=2)
        ttk.Entry(form, textvariable=self.emp_invoice).grid(row=1, column=3)
        ttk.Button(form, text="Add Employee", command=self.add_employee).grid(row=1, column=4)

        # Employee Table
        self.emp_tree = ttk.Treeview(tab, columns=("ID","Name","Start","End","Wage","Invoice"), show="headings")
        for col in self.emp_tree["columns"]:
            self.emp_tree.heading(col, text=col)
            self.emp_tree.column(col, width=100, anchor="center")
        self.emp_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Refresh Button
        ttk.Button(tab, text="Refresh", command=self.refresh_employees).pack(pady=2)

        # Edit and Delete Buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Edit Selected Employee", command=self.edit_employee).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Selected Employee", command=self.delete_employee).pack(side=tk.LEFT, padx=5)
    def edit_employee(self):
        selected = self.emp_tree.selection()
        if not selected:
            messagebox.showerror("Error", "No employee selected.")
            return
        emp_values = self.emp_tree.item(selected[0])["values"]
        emp_id = emp_values[0]
        # Pre-fill form fields
        self.emp_name.set(emp_values[1])
        self.emp_start.set(emp_values[2])
        self.emp_end.set(emp_values[3] if emp_values[3] else "")
        self.emp_wage.set(f"{float(emp_values[4]):.2f}")
        self.emp_invoice.set(f"{float(emp_values[5]):.2f}")
        # Change Add button to Save
        for child in self.emp_tree.master.winfo_children():
            if isinstance(child, ttk.LabelFrame) and child.cget("text") == "Add/Edit Employee":
                for btn in child.winfo_children():
                    if isinstance(btn, ttk.Button) and btn.cget("text") == "Add Employee":
                        btn.config(text="Save Changes", command=lambda eid=emp_id: self.save_employee_edit(eid))
                        break

    def save_employee_edit(self, emp_id):
        name = self.emp_name.get()
        start = self.emp_start.get()
        end = self.emp_end.get() or None
        try:
            wage = float(self.emp_wage.get())
            invoice = float(self.emp_invoice.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid wage or invoice rate.")
            return
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("UPDATE employees SET name = ?, start_date = ?, end_date = ?, wage_rate = ?, invoice_rate = ? WHERE id = ?", (name, start, end, wage, invoice, emp_id))
        conn.commit()
        conn.close()
        self.refresh_employees()
        messagebox.showinfo("Success", f"Employee {name} updated.")
        # Restore Add button
        for child in self.emp_tree.master.winfo_children():
            if isinstance(child, ttk.LabelFrame) and child.cget("text") == "Add/Edit Employee":
                for btn in child.winfo_children():
                    if isinstance(btn, ttk.Button) and btn.cget("text") == "Save Changes":
                        btn.config(text="Add Employee", command=self.add_employee)
                        break
        self.refresh_employees()

    def delete_employee(self):
        selected = self.emp_tree.selection()
        if not selected:
            messagebox.showerror("Error", "No employee selected.")
            return
        emp_id = self.emp_tree.item(selected[0])["values"][0]
        confirm = messagebox.askyesno("Confirm Delete", f"Delete employee ID {emp_id}? This cannot be undone.")
        if confirm:
            conn = sqlite3.connect(DB)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            conn.commit()
            conn.close()
            self.refresh_employees()
            messagebox.showinfo("Deleted", f"Employee ID {emp_id} deleted.")

    def add_employee(self):
        name = self.emp_name.get()
        start = self.emp_start.get()
        end = self.emp_end.get() or None
        try:
            wage = float(self.emp_wage.get())
            invoice = float(self.emp_invoice.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid wage or invoice rate.")
            return
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        # Auto-close previous rate
        if end is None:
            cursor.execute("SELECT id, start_date FROM employees WHERE name = ? AND end_date IS NULL ORDER BY start_date DESC LIMIT 1", (name,))
            prev = cursor.fetchone()
            if prev:
                from datetime import datetime, timedelta
                prev_end = (datetime.strptime(start, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
                cursor.execute("UPDATE employees SET end_date = ? WHERE id = ?", (prev_end, prev[0]))
        cursor.execute("INSERT INTO employees (name, start_date, end_date, wage_rate, invoice_rate) VALUES (?, ?, ?, ?, ?)", (name, start, end, wage, invoice))
        conn.commit()
        conn.close()
        self.refresh_employees()
        messagebox.showinfo("Success", f"Employee {name} added.")

    def refresh_employees(self):
        for i in self.emp_tree.get_children():
            self.emp_tree.delete(i)
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, start_date, end_date, wage_rate, invoice_rate FROM employees")
        rows = cursor.fetchall()
        for row in rows:
            self.emp_tree.insert('', 'end', values=row)
        conn.close()
        # Auto-fit columns
        for col in self.emp_tree["columns"]:
            max_width = max([len(str(self.emp_tree.set(k, col))) for k in self.emp_tree.get_children()] + [len(col)]) * 9
            self.emp_tree.column(col, width=max_width)

    def create_worklog_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Work Logs")
        form = ttk.LabelFrame(tab, text="Log Work Hours")
        form.pack(fill=tk.X, padx=10, pady=5)
        self.log_emp = tk.StringVar()
        self.log_company = tk.StringVar()
        self.log_job = tk.StringVar()
        self.log_date = tk.StringVar()
        self.log_start = tk.StringVar()
        self.log_end = tk.StringVar()
        self.log_break = tk.StringVar()
        ttk.Label(form, text="Employee Name:").grid(row=0, column=0)
        ttk.Entry(form, textvariable=self.log_emp).grid(row=0, column=1)
        ttk.Label(form, text="Company:").grid(row=0, column=2)
        ttk.Entry(form, textvariable=self.log_company).grid(row=0, column=3)
        ttk.Label(form, text="Job Name:").grid(row=0, column=4)
        ttk.Entry(form, textvariable=self.log_job).grid(row=0, column=5)
        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=1, column=0)
        ttk.Entry(form, textvariable=self.log_date).grid(row=1, column=1)
        ttk.Label(form, text="Start Time (HH:MM):").grid(row=1, column=2)
        ttk.Entry(form, textvariable=self.log_start).grid(row=1, column=3)
        ttk.Label(form, text="End Time (HH:MM):").grid(row=1, column=4)
        ttk.Entry(form, textvariable=self.log_end).grid(row=1, column=5)
        ttk.Label(form, text="Break (min or HH:MM):").grid(row=2, column=0)
        ttk.Entry(form, textvariable=self.log_break).grid(row=2, column=1)
        ttk.Button(form, text="Log Work", command=self.log_work).grid(row=2, column=2)
        # Work Log Table
        self.work_tree = ttk.Treeview(tab, columns=("ID","Employee","Company","Job","Date","Start","End","Break","Hours"), show="headings")
        for col in self.work_tree["columns"]:
            self.work_tree.heading(col, text=col)
            self.work_tree.column(col, width=100, anchor="center")
        self.work_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        # Edit and Delete Buttons for Work Logs
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Edit Selected Work Log", command=self.edit_worklog).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Selected Work Log", command=self.delete_worklog).pack(side=tk.LEFT, padx=5)

    def log_work(self):
        name = self.log_emp.get()
        company = self.log_company.get()
        job = self.log_job.get()
        date = self.log_date.get()
        start = self.log_start.get()
        end = self.log_end.get()
        break_input = self.log_break.get()
        # Validate break
        try:
            if ":" in break_input:
                h, m = map(int, break_input.split(":"))
                break_minutes = h * 60 + m
            else:
                break_minutes = int(break_input)
        except Exception:
            messagebox.showerror("Error", "Invalid break format.")
            return
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        # Get employee ID
        cursor.execute("SELECT id FROM employees WHERE name = ? AND (start_date <= ? AND (end_date IS NULL OR end_date >= ?))", (name, date, date))
        emp = cursor.fetchone()
        if not emp:
            messagebox.showerror("Error", "Employee not found or no rate for this date.")
            conn.close()
            return
        employee_id = emp[0]
        # Get job ID, create if missing
        cursor.execute("SELECT id FROM jobs WHERE company = ? AND job_name = ?", (company, job))
        job_row = cursor.fetchone()
        if not job_row:
            cursor.execute("INSERT INTO jobs (company, job_name) VALUES (?, ?)", (company, job))
            conn.commit()
            cursor.execute("SELECT id FROM jobs WHERE company = ? AND job_name = ?", (company, job))
            job_row = cursor.fetchone()
        job_id = job_row[0]
        # Calculate hours
        from datetime import datetime
        fmt = "%H:%M"
        start_dt = datetime.strptime(start, fmt)
        end_dt = datetime.strptime(end, fmt)
        total_minutes = (end_dt - start_dt).seconds / 60 - break_minutes
        hours_worked = round(total_minutes / 60, 2)
        cursor.execute("INSERT INTO work_logs (employee_id, job_id, date, start_time, end_time, break_minutes, hours_worked) VALUES (?, ?, ?, ?, ?, ?, ?)", (employee_id, job_id, date, start, end, break_minutes, hours_worked))
        conn.commit()
        conn.close()
        self.refresh_worklogs()
        messagebox.showinfo("Success", f"Logged {hours_worked} hrs for {name} on {date}.")

    def refresh_worklogs(self):
        for i in self.work_tree.get_children():
            self.work_tree.delete(i)
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT w.id, e.name, j.company, j.job_name, w.date, w.start_time, w.end_time, w.break_minutes, w.hours_worked
            FROM work_logs w
            JOIN employees e ON w.employee_id = e.id
            JOIN jobs j ON w.job_id = j.id
            ORDER BY w.date DESC
        """)
        rows = cursor.fetchall()
        for row in rows:
            self.work_tree.insert('', 'end', values=row)
        conn.close()
        # Auto-fit columns
        for col in self.work_tree["columns"]:
            max_width = max([len(str(self.work_tree.set(k, col))) for k in self.work_tree.get_children()] + [len(col)]) * 9
            self.work_tree.column(col, width=max_width)

    def create_invoice_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Invoice Summary")
        self.invoice_tree = ttk.Treeview(tab, columns=("Employee","Company","Job","Date","Start","End","Hours","Wage","Invoice","Wage Total","Invoice Total"), show="headings")
        for col in self.invoice_tree["columns"]:
            self.invoice_tree.heading(col, text=col)
            self.invoice_tree.column(col, width=100, anchor="center")
        self.invoice_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.refresh_invoice()

    def refresh_invoice(self):
        for i in self.invoice_tree.get_children():
            self.invoice_tree.delete(i)
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.name, j.company, j.job_name, w.date, w.start_time, w.end_time, w.hours_worked,
                   e.wage_rate, e.invoice_rate,
                   w.hours_worked * e.wage_rate AS wage_total,
                   w.hours_worked * e.invoice_rate AS invoice_total
            FROM work_logs w
            JOIN employees e ON w.employee_id = e.id
            JOIN jobs j ON w.job_id = j.id
            ORDER BY w.date DESC
        """)
        rows = cursor.fetchall()
        for row in rows:
            self.invoice_tree.insert('', 'end', values=row)
        conn.close()
        # Auto-fit columns
        for col in self.invoice_tree["columns"]:
            max_width = max([len(str(self.invoice_tree.set(k, col))) for k in self.invoice_tree.get_children()] + [len(col)]) * 9
            self.invoice_tree.column(col, width=max_width)

    def create_export_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Export Invoice")
        ttk.Label(tab, text="Export invoice summary to Excel (.xlsx)").pack(pady=10)
        self.export_filename = tk.StringVar(value="invoice_export.xlsx")
        ttk.Entry(tab, textvariable=self.export_filename, width=40).pack(pady=5)
        ttk.Button(tab, text="Export", command=self.export_invoice).pack(pady=5)

    def export_invoice(self):
        filename = self.export_filename.get()
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.name, j.company, j.job_name, w.date, w.start_time, w.end_time, w.hours_worked,
                   e.wage_rate, e.invoice_rate,
                   w.hours_worked * e.wage_rate AS wage_total,
                   w.hours_worked * e.invoice_rate AS invoice_total
            FROM work_logs w
            JOIN employees e ON w.employee_id = e.id
            JOIN jobs j ON w.job_id = j.id
            ORDER BY w.date DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Invoice"
        headers = ["Employee Name", "Company", "Job Name", "Date", "Start Time", "End Time", "Total Hours", "Wage Rate (€)", "Invoice Rate (€)", "Wage Total (€)", "Invoice Total (€)"]
        ws.append(headers)
        for row in rows:
            ws.append(list(row))
        wb.save(filename)
        messagebox.showinfo("Exported", f"Invoice exported to {filename}")

    def edit_worklog(self):
        selected = self.work_tree.selection()
        if not selected:
            messagebox.showerror("Error", "No work log selected.")
            return
        log_values = self.work_tree.item(selected[0])["values"]
        log_id = log_values[0]
        # Pre-fill form fields
        self.log_emp.set(log_values[1])
        self.log_company.set(log_values[2])
        self.log_job.set(log_values[3])
        self.log_date.set(log_values[4])
        self.log_start.set(log_values[5])
        self.log_end.set(log_values[6])
        self.log_break.set(str(log_values[7]))
        # Change Log Work button to Save
        for child in self.work_tree.master.winfo_children():
            if isinstance(child, ttk.LabelFrame) and child.cget("text") == "Log Work Hours":
                for btn in child.winfo_children():
                    if isinstance(btn, ttk.Button) and btn.cget("text") == "Log Work":
                        btn.config(text="Save Changes", command=lambda lid=log_id: self.save_worklog_edit(lid))
                        break

    def save_worklog_edit(self, log_id):
        name = self.log_emp.get()
        company = self.log_company.get()
        job = self.log_job.get()
        date = self.log_date.get()
        start = self.log_start.get()
        end = self.log_end.get()
        break_input = self.log_break.get()
        try:
            if ":" in break_input:
                h, m = map(int, break_input.split(":"))
                break_minutes = h * 60 + m
            else:
                break_minutes = int(break_input)
        except Exception:
            messagebox.showerror("Error", "Invalid break format.")
            return
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        # Get employee ID
        cursor.execute("SELECT id FROM employees WHERE name = ? AND (start_date <= ? AND (end_date IS NULL OR end_date >= ?))", (name, date, date))
        emp = cursor.fetchone()
        if not emp:
            messagebox.showerror("Error", "Employee not found or no rate for this date.")
            conn.close()
            return
        employee_id = emp[0]
        # Get job ID, create if missing
        cursor.execute("SELECT id FROM jobs WHERE company = ? AND job_name = ?", (company, job))
        job_row = cursor.fetchone()
        if not job_row:
            cursor.execute("INSERT INTO jobs (company, job_name) VALUES (?, ?)", (company, job))
            conn.commit()
            cursor.execute("SELECT id FROM jobs WHERE company = ? AND job_name = ?", (company, job))
            job_row = cursor.fetchone()
        job_id = job_row[0]
        # Calculate hours
        from datetime import datetime
        fmt = "%H:%M"
        start_dt = datetime.strptime(start, fmt)
        end_dt = datetime.strptime(end, fmt)
        total_minutes = (end_dt - start_dt).seconds / 60 - break_minutes
        hours_worked = round(total_minutes / 60, 2)
        cursor.execute("UPDATE work_logs SET employee_id = ?, job_id = ?, date = ?, start_time = ?, end_time = ?, break_minutes = ?, hours_worked = ? WHERE id = ?", (employee_id, job_id, date, start, end, break_minutes, hours_worked, log_id))
        conn.commit()
        conn.close()
        self.refresh_worklogs()
        messagebox.showinfo("Success", f"Work log updated.")
        # Restore Log Work button
        for child in self.work_tree.master.winfo_children():
            if isinstance(child, ttk.LabelFrame) and child.cget("text") == "Log Work Hours":
                for btn in child.winfo_children():
                    if isinstance(btn, ttk.Button) and btn.cget("text") == "Save Changes":
                        btn.config(text="Log Work", command=self.log_work)
                        break

    def delete_worklog(self):
        selected = self.work_tree.selection()
        if not selected:
            messagebox.showerror("Error", "No work log selected.")
            return
        log_id = self.work_tree.item(selected[0])["values"][0]
        confirm = messagebox.askyesno("Confirm Delete", f"Delete work log ID {log_id}? This cannot be undone.")
        if confirm:
            conn = sqlite3.connect(DB)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM work_logs WHERE id = ?", (log_id,))
            conn.commit()
            conn.close()
            self.refresh_worklogs()
            messagebox.showinfo("Deleted", f"Work log ID {log_id} deleted.")

if __name__ == "__main__":
    app = PayrollApp()
    app.mainloop()
