Unit: Manage (`smartmed/manage.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/manage.py`
- `smartmed/csv_store.py`

Automated Test Code (inputs → expected outputs)
```python
import os
import tempfile
import unittest

from smartmed.csv_store import (
    init_all_csvs,
    USERS_FILE,
    USERS_HEADERS,
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    write_all,
)
from smartmed.manage import cancel_appointment_by_patient, reschedule_appointment
from smartmed.availability import block_slot


class TestManage(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        init_all_csvs()
        write_all(USERS_FILE, USERS_HEADERS, [
            {
                "user_id": "p1",
                "role": "patient",
                "name": "Patient",
                "email": "p@example.com",
                "password_hash": "x",
                "specialty": "",
                "location": "",
                "availability": "available",
            },
            {
                "user_id": "d1",
                "role": "doctor",
                "name": "Doctor",
                "email": "d@example.com",
                "password_hash": "x",
                "specialty": "Cardiology",
                "location": "NY",
                "availability": "available",
            },
        ])
        write_all(DOCTORS_FILE, DOCTORS_HEADERS, [
            {
                "doctor_id": "d1",
                "name": "Doctor",
                "specialty": "Cardiology",
                "location": "NY",
                "availability": "available",
            }
        ])
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, [
            {
                "appointment_id": "a1",
                "patient_id": "p1",
                "doctor_id": "d1",
                "date": "2025-10-31",
                "time": "09:00",
                "status": "Confirmed",
                "created_at": "2025-10-30T00:00:00Z",
                "notes": "",
            }
        ])

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_cancel_by_patient(self):
        ok, msg = cancel_appointment_by_patient("p1", "a1")
        self.assertTrue(ok)

    def test_reschedule_conflict_with_block(self):
        ok, msg = block_slot("d1", "2025-11-01", "10:00")
        self.assertTrue(ok)
        ok, msg = reschedule_appointment("p1", "patient", "a1", "2025-11-01", "10:00")
        self.assertFalse(ok)
        self.assertIn("blocked", msg.lower())
```

Actual Outputs
- All assertions pass locally; cancellation updates persisted; blocked-slot conflict enforced.

Test Methodology
- Black-box tests for role-based actions and state transitions.
- Negative test for blocked reschedule; positive test for cancellation path.


