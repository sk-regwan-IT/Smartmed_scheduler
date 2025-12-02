SmartMed Scheduler
==================

An interactive Streamlit web application for scheduling and managing medical appointments backed by CSV files. Designed for lightweight local testing and educational use.

Features
--------
- F1 Register: Patients and doctors can create accounts; passwords hashed with bcrypt.
- F2 View: Patients browse doctors by specialty/location; doctors view schedules.
- F3 Book: Patients request appointments using available time slots; overlap-safe booking.
- F4 Manage: Doctors update statuses (Confirmed, Completed, Cancelled).
- F5 Analyze: Optional AI insights via OpenAI (busiest day, patterns).

Project Structure
-----------------
- `app.py`: Streamlit application entrypoint
- `smartmed/`: Core modules (CSV storage, auth, booking, etc.)
- `data/`: CSV files for users, doctors, appointments
- `tests/`: Unit tests for CSV ops and booking
- `.streamlit/secrets.toml.example`: Example for OpenAI API key

Quick Start
-----------
1) Create and activate a virtual environment

```bash
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
```

2) (Optional) Configure OpenAI API key for AI analysis

- Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your key, or set `OPENAI_API_KEY` in your environment.

3) Run the app

```bash
streamlit run app.py
```

Data Storage
------------
CSV files are stored under `data/` by default. You can override the storage directory by setting the environment variable `SMARTMED_DATA_DIR` (useful in tests or sandboxed runs).

CSV Schemas:
- `users.csv`: `user_id,role,name,email,password_hash,specialty,location,availability`
- `doctors.csv`: `doctor_id,name,specialty,location,availability`
- `appointments.csv`: `appointment_id,patient_id,doctor_id,date,time,status,created_at,notes`

Testing
-------
Run unit tests:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

Security Notes
--------------
- Passwords are hashed with bcrypt; CSVs should be stored on secure disks.
- This prototype is not intended for production without additional hardening (auth sessions, audit logs, rate limiting, etc.).

Project Report
--------------
See the full report in `docs/Project_Report.md` for architecture, features, data model, testing, and future work.


