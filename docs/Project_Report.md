## SmartMed Scheduler — Project Report

### Executive Summary
SmartMed Scheduler is a Streamlit-based appointment management prototype for small medical practices. It allows patients to register, discover doctors by specialty/location, and book appointments; and enables doctors to manage schedules, update statuses, block time slots, and analyze basic trends. The system persists data in CSV files, demonstrating lightweight storage, data integrity practices (atomic writes, basic locking), and a modular Python design suitable for demos and coursework.

### Objectives
- Provide a minimal, easy-to-run scheduling system without a database.
- Demonstrate CSV-backed data management with consistency and validation.
- Showcase core workflows (register, view, book, manage, analyze) plus realistic adverse-condition handling.

### Technology Stack
- **Frontend/UI**: Streamlit
- **Language**: Python 3.9+
- **Data Storage**: CSV files (users, doctors, appointments, doctor unavailability)
- **Libraries**: pandas, bcrypt, altair, python-dateutil, optionally OpenAI for analysis

### Architecture Overview
- **Streamlit app** (`app.py`): Orchestrates views for patients and doctors; renders forms, tables, charts.
- **Modules** (`smartmed/`):
  - `csv_store.py`: Atomic CSV reads/writes with file-level locking (POSIX `fcntl` best-effort), header enforcement.
  - `auth.py`: Registration and login with bcrypt password hashing.
  - `booking.py`: Validations, slot generation, overlap prevention, booking creation.
  - `manage.py`: Status updates (Confirmed/Completed/Cancelled), cancel and reschedule flows.
  - `view.py`: Doctor listing and filtered retrieval; patient/doctor appointment queries.
  - `availability.py`: Doctor-specific slot blocking/unblocking per date/time.
  - `ai.py`: Analysis summaries; uses OpenAI when `OPENAI_API_KEY` is set; otherwise a safe fallback.
  - `seed.py`: Sample doctors/patients and initial appointments for quicker demos.
  - `utils.py`: Date/time parsing and slot generation.

### Data Model (CSV Schemas)
- `users.csv`: `user_id,role,name,email,password_hash,specialty,location,availability`
- `doctors.csv`: `doctor_id,name,specialty,location,availability`
- `appointments.csv`: `appointment_id,patient_id,doctor_id,date,time,status,created_at,notes`
- `doctor_unavailability.csv`: `doctor_id,date,time`

Notes:
- Passwords are stored as bcrypt hashes; never plaintext.
- Atomic writes via temp-file replacement prevent partial writes.

### Features
- **F1 Register**: Patients and doctors can sign up. Doctors must provide specialty and location. Duplicate emails prevented.
- **F2 View**: Patients browse doctors by specialty/location; doctors see their schedule.
- **F3 Book**: Patients request appointments for available slots. Validations include date/time format, doctor availability, blocked slots, and conflict checks.
- **F4 Manage**: Doctors update statuses (Confirmed, Completed, Cancelled).
- **F5 Analyze**: AI assistant summarizes trends (e.g., busiest day). Falls back to local aggregate summary without an API key.

Enhancements added:
- **Slot Blocking/Unblocking**: Doctors block specific date/time slots; booking logic respects blocks.
- **Cancel & Reschedule**: Patients cancel/reschedule their own appointments; doctors can reschedule theirs.
- **CSV Export**: Download doctor lists, patient appointments, and doctor schedules.
- **Charts**: Basic bar chart for doctor’s appointments per day.

### Adverse Conditions and Handling (Focus on F3)
- **Duplicate Slot Booking**: Conflict detection prevents two bookings for the same doctor/date/time unless the prior is cancelled. Unit test simulates concurrent attempts; only one succeeds.
- **Invalid Input**: Strict date (`YYYY-MM-DD`) and time (`HH:MM`) checks; user-facing error messages.
- **CSV Access Error**: Writes are atomic with retry on append; exceptions bubble up to the UI with clear messages.
- **Doctor Unavailable / Blocked**: Booking fails with guidance when a doctor is marked unavailable or has blocked the selected slot.

### UI/UX Flows
- **Patient**:
  - Register/login → View doctors (filter by specialty/location) → Book appointment (date/slot) → Manage: cancel/reschedule → Analyze usage.
- **Doctor**:
  - Login → View schedule → Manage statuses and reschedule → Block/unblock slots → Analyze with chart and optional AI.

### Security & Privacy Considerations
- Bcrypt password hashing; email uniqueness enforced.
- CSV files are local; recommend OS/disk-level protections for confidentiality.
- No session tokens beyond Streamlit’s session state (prototype). Production would need real auth sessions, CSRF protections, audit logging.

### Testing Strategy
- **Unit Tests** (`tests/`):
  - `test_csv_store.py`: Header initialization, read/write invariants.
  - `test_booking.py`: Invalid inputs, duplicate slot race, doctor unavailability.
  - `test_manage.py`: Patient cancellation, rescheduling blocked-slot conflict.
- **Manual System Tests** via Streamlit: Registration, booking, status updates, slot blocking, and analysis.

### Installation & Usage
1. Create virtual environment and install dependencies:
   - `python3 -m venv .venv && source .venv/bin/activate`
   - `pip install -U pip && pip install -r requirements.txt`
2. (Optional) Set `OPENAI_API_KEY` for AI analysis.
3. Run: `streamlit run app.py`
4. Tests: `python -m unittest discover -s tests -p "test_*.py"`

Environment variables:
- `SMARTMED_DATA_DIR`: override CSV storage directory.
- `OPENAI_API_KEY`: enable ChatGPT analysis.

### Seed Data & Sample Accounts
- Doctors: `alice.smith@example.com` / `password123`; `bob.johnson@example.com` / `password123`
- Patients: `john.doe@example.com` / `password123`; `jane.miller@example.com` / `password123`
- Some initial appointments are pre-created; use rescheduling/cancellation to explore.

### Results & Observations
- CSV-based approach is sufficient for small prototypes; atomic writes and simple locking improve reliability.
- Concurrency tests show duplicate bookings are prevented in simulated races.
- Streamlit enables fast iteration on UI but lacks production auth/session controls.

### Limitations
- No real authentication/session management beyond Streamlit session state.
- CSVs are not scalable for high write concurrency or large datasets.
- No email/SMS notifications or calendar integrations.

### Future Enhancements
- OAuth-based auth and session management; role-based access control (RBAC).
- Weekly availability templates and variable slot durations.
- Reminder notifications (email/SMS) and iCal/Google Calendar sync.
- Audit logging and analytics dashboards.
- Migration path to a relational database (SQLite/Postgres) with ORM.

### Team Roles & Responsibilities
- **Ravi Boddu (Developer)**: F1 (Register) and F3 (Book); CSV write/update logic; input validation.
- **Kiran Boddu (Data & Testing)**: F2 (View), F4 (Manage), F5 (Analyze); ChatGPT integration; responsive UI; data model design; file consistency; unit/system testing.

### Appendix A: Module APIs (High-Level)
- `auth.register_user(name, email, password, role, specialty?, location?) -> (ok, msg)`
- `auth.login_user(email, password) -> (ok, msg, user)`
- `booking.list_available_slots(doctor_id, date) -> ["HH:MM", ...]`
- `booking.book_appointment(patient_id, doctor_id, date, time, notes?) -> (ok, msg, row)`
- `manage.update_appointment_status(appointment_id, status) -> (ok, msg)`
- `manage.cancel_appointment_by_patient(patient_id, appointment_id) -> (ok, msg)`
- `manage.reschedule_appointment(user_id, role, appointment_id, new_date, new_time) -> (ok, msg)`
- `availability.block_slot(doctor_id, date, time) -> (ok, msg)` / `availability.unblock_slot(...)`
- `view.list_doctors(specialty?, location?) -> [doctor dict]`
- `view.get_patient_appointments(patient_id)` / `view.get_doctor_appointments(doctor_id)`
- `ai.analyze_appointments(query) -> str`



