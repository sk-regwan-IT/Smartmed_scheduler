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


