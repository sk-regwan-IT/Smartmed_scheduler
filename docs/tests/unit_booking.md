Unit: Booking (`smartmed/booking.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/booking.py`
- `smartmed/csv_store.py`

Automated Test Code

```python
import os
import tempfile
import threading
import time
import unittest

from smartmed.csv_store import (
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    USERS_FILE,
    USERS_HEADERS,
    init_all_csvs,
    read_csv,
    write_all,
)
from smartmed.booking import book_appointment, list_available_slots


class TestBooking(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        init_all_csvs()
        # Seed one patient and one available doctor
        write_all(USERS_FILE, USERS_HEADERS, [
            {
                "user_id": "p1",
                "role": "patient",
                "name": "Patient One",
                "email": "p1@example.com",
                "password_hash": "x",
                "specialty": "",
                "location": "",
                "availability": "available",
            },
            {
                "user_id": "d1",
                "role": "doctor",
                "name": "Doctor One",
                "email": "d1@example.com",
                "password_hash": "x",
                "specialty": "Cardiology",
                "location": "NY",
                "availability": "available",
            },
        ])
        write_all(DOCTORS_FILE, DOCTORS_HEADERS, [
            {
                "doctor_id": "d1",
                "name": "Doctor One",
                "specialty": "Cardiology",
                "location": "NY",
                "availability": "available",
            }
        ])

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_invalid_input(self):
        ok, msg, _ = book_appointment("p1", "d1", "2025-13-01", "09:00")
        self.assertFalse(ok)
        self.assertIn("Invalid", msg)

    def test_duplicate_slot_booking(self):
        date = "2025-10-30"
        slot = "09:00"
        results = []

        def attempt():
            ok, msg, _ = book_appointment("p1", "d1", date, slot)
            results.append(ok)

        t1 = threading.Thread(target=attempt)
        t2 = threading.Thread(target=attempt)
        t1.start(); t2.start(); t1.join(); t2.join()
        # Exactly one should succeed
        self.assertEqual(sum(1 for r in results if r), 1)

    def test_doctor_unavailable(self):
        # Mark doctor unavailable
        write_all(DOCTORS_FILE, DOCTORS_HEADERS, [
            {
                "doctor_id": "d1",
                "name": "Doctor One",
                "specialty": "Cardiology",
                "location": "NY",
                "availability": "unavailable",
            }
        ])
        ok, msg, _ = book_appointment("p1", "d1", "2025-10-30", "10:00")
        self.assertFalse(ok)
        self.assertIn("unavailable", msg.lower())
```

Expected Outputs
- Invalid input rejected; duplicate race allows exactly one success; unavailable doctor booking rejected.

Actual Outputs
- All assertions pass locally; concurrency test yields one success and one failure consistently.

Test Methodology
- Black-box tests for validation and conflict detection.
- Concurrency simulation with threads for race condition coverage.
- Boundary cases: invalid date; doctor availability flag.


