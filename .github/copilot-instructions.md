# Copilot Instructions for Payroll Program

## Project Overview
This is a simple payroll and employee tracking system using Python and SQLite. The main components are:
- `main_menu.py`: Interactive CLI for all major operations (add/view employees, add jobs, log work, generate invoices, edit records).
- `add_employee.py` & `employee_menu.py`: Functions and menus for adding employees.
- `setup.py`: Initializes the SQLite database (`employee_tracker.db`) with required tables.
- `main.py`: Example script for batch employee entry using `add_employee`.

## Architecture & Data Flow
- All data is stored in `employee_tracker.db` (SQLite).
- Employees, jobs, and work logs are separate tables. Foreign keys link logs to employees and jobs.
- Most business logic is in `main_menu.py`, which provides a menu-driven workflow for all CRUD and reporting operations.
- Employee rates can change over time; new records are added for each rate period.

## Developer Workflows
- **Database Setup:** Run `setup.py` once to create tables before using other scripts.
- **Main Menu:** Run `main_menu.py` for interactive CLI. All features are accessible here.
- **Batch Add:** Use `main.py` for scripted employee entry (calls `add_employee`).
- **Employee Entry:** Use `employee_menu.py` for a focused employee entry menu.
- **Debugging:** Print statements are used for feedback. Errors are handled with simple messages.

## Conventions & Patterns
**Employee Rate Change Handling:**
When an employee's wage or invoice rate changes, add a new employee record with the same name, new start date, and new rates. The system will automatically set the previous record's `end_date` to the day before the new rate starts. This ensures historical work logs use the correct rate for the date worked.

## Integration Points
- No external dependencies beyond Python standard library (`sqlite3`, `datetime`).
- No network or API integration.
- All scripts expect to run in the same directory as `employee_tracker.db`.

## Examples
  ```python
  add_employee("Mick", "2025-01-01", "2025-09-30", 15.00, 30.00)
  ```
  - Prompts for employee, job, date, start/end time, break duration
  - Calculates hours and stores in `work_logs`
  # Scenario: Employee rate change
  # Mick's rate increases on 2025-10-01
  add_employee("Mick", "2025-10-01", None, 17.00, 34.00)
  # The previous record's end_date is automatically set to 2025-09-30
- Generating invoice summary:
  - Aggregates work logs, multiplies by rates, prints summary

## Key Files
- `main_menu.py`: All-in-one CLI, main business logic
- `setup.py`: Database/table creation
- `add_employee.py`, `employee_menu.py`: Employee entry helpers
- `main.py`: Batch employee entry

---
If any section is unclear or missing, please provide feedback so instructions can be improved for future AI agents.
