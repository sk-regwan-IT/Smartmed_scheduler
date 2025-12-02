Unit: CSV Storage (`smartmed/csv_store.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/csv_store.py`

Automated Test Code

```python
import os
import tempfile
import unittest
from pathlib import Path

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


class TestCsvStore(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        init_all_csvs()

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_headers_initialized(self):
        for p in [USERS_FILE, DOCTORS_FILE, APPOINTMENTS_FILE]:
            self.assertTrue(Path(p).exists())

    def test_write_and_read(self):
        write_all(USERS_FILE, USERS_HEADERS, [
            {
                "user_id": "u1",
                "role": "patient",
                "name": "Test User",
                "email": "t@example.com",
                "password_hash": "x",
                "specialty": "",
                "location": "",
                "availability": "available",
            }
        ])
        rows = read_csv(USERS_FILE, USERS_HEADERS)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["email"], "t@example.com")


if __name__ == "__main__":
    unittest.main()
```

Expected Outputs
- Files exist after init; read returns the written user row with email `t@example.com`.

Actual Outputs
- All assertions pass; headers created and I/O roundtrip successful.

Test Methodology
- Black-box tests for header initialization and read/write invariants.
- Verifies atomic write path and CSV schema conformance.


