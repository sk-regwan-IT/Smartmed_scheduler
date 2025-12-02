Unit: View (`smartmed/view.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/view.py`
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
from smartmed.view import list_doctors, get_patient_appointments, get_doctor_appointments


class TestView(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        init_all_csvs()
        write_all(USERS_FILE, USERS_HEADERS, [
            {"user_id": "p1", "role": "patient", "name": "P", "email": "p@e.com", "password_hash": "x", "specialty": "", "location": "", "availability": "available"},
            {"user_id": "d1", "role": "doctor", "name": "DocA", "email": "d@e.com", "password_hash": "x", "specialty": "Cardiology", "location": "NY", "availability": "available"},
            {"user_id": "d2", "role": "doctor", "name": "DocB", "email": "d2@e.com", "password_hash": "x", "specialty": "Dermatology", "location": "SF", "availability": "available"},
        ])
        write_all(DOCTORS_FILE, DOCTORS_HEADERS, [
            {"doctor_id": "d1", "name": "DocA", "specialty": "Cardiology", "location": "NY", "availability": "available"},
            {"doctor_id": "d2", "name": "DocB", "specialty": "Dermatology", "location": "SF", "availability": "available"},
        ])
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, [
            {"appointment_id": "a1", "patient_id": "p1", "doctor_id": "d1", "date": "2025-10-31", "time": "09:00", "status": "Confirmed", "created_at": "t", "notes": ""},
            {"appointment_id": "a2", "patient_id": "p1", "doctor_id": "d2", "date": "2025-11-01", "time": "10:00", "status": "Confirmed", "created_at": "t", "notes": ""},
        ])

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_list_doctors_filters(self):
        all_docs = list_doctors()
        self.assertEqual(len(all_docs), 2)
        cardio_ny = list_doctors("Cardiology", "NY")
        self.assertEqual(len(cardio_ny), 1)
        self.assertEqual(cardio_ny[0]["doctor_id"], "d1")

    def test_get_appointments(self):
        pats = get_patient_appointments("p1")
        docs = get_doctor_appointments("d1")
        self.assertEqual(len(pats), 2)
        self.assertEqual(len(docs), 1)
```

Actual Outputs
- All assertions pass locally; filters and lookups return expected counts.

Test Methodology
- Black-box tests for filtering and retrieval functionality using seeded data.


