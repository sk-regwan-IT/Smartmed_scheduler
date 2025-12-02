import os
import tempfile
import unittest

from smartmed.csv_store import (
    init_all_csvs,
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    write_all,
)
from smartmed.ai import analyze_appointments


class TestAI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        os.environ.pop("OPENAI_API_KEY", None)  # force fallback
        init_all_csvs()
        write_all(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, [
            {"appointment_id": "a1", "patient_id": "p1", "doctor_id": "d1", "date": "2025-11-01", "time": "09:00", "status": "Confirmed", "created_at": "t", "notes": ""},
            {"appointment_id": "a2", "patient_id": "p2", "doctor_id": "d1", "date": "2025-11-01", "time": "10:00", "status": "Confirmed", "created_at": "t", "notes": ""},
            {"appointment_id": "a3", "patient_id": "p1", "doctor_id": "d2", "date": "2025-11-02", "time": "09:00", "status": "Cancelled", "created_at": "t", "notes": ""},
        ])

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_fallback_summary(self):
        summary = analyze_appointments("What is the busiest day?")
        self.assertIsInstance(summary, str)
        self.assertIn("Busiest day", summary)


