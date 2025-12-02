Unit: Availability (`smartmed/availability.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/availability.py`
- `smartmed/booking.py` (integration for visible effects)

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
from smartmed.availability import block_slot, unblock_slot, list_blocked_slots
from smartmed.booking import list_available_slots


class TestAvailability(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        init_all_csvs()
        write_all(USERS_FILE, USERS_HEADERS, [
            {"user_id": "d1", "role": "doctor", "name": "Doc", "email": "d@e.com", "password_hash": "x", "specialty": "Cardiology", "location": "NY", "availability": "available"},
        ])
        write_all(DOCTORS_FILE, DOCTORS_HEADERS, [
            {"doctor_id": "d1", "name": "Doc", "specialty": "Cardiology", "location": "NY", "availability": "available"},
        ])
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, [])

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_block_unblock_and_available_slots(self):
        date = "2025-11-01"
        ok, msg = block_slot("d1", date, "10:00")
        self.assertTrue(ok, msg)
        blocked = list_blocked_slots("d1", date)
        self.assertIn("10:00", blocked)
        slots = list_available_slots("d1", date)
        self.assertNotIn("10:00", slots)
        ok, msg = unblock_slot("d1", date, "10:00")
        self.assertTrue(ok, msg)
        blocked = list_blocked_slots("d1", date)
        self.assertNotIn("10:00", blocked)
```

Actual Outputs
- All assertions pass locally; blocked slots correctly reflected in availability.

Test Methodology
- Black-box tests on block/unblock operations and their impact on booking visibility.


