import os
import tempfile
import unittest

from smartmed.csv_store import init_all_csvs
from smartmed.auth import register_user, login_user


class TestAuth(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["SMARTMED_DATA_DIR"] = self.tmpdir.name
        init_all_csvs()

    def tearDown(self):
        self.tmpdir.cleanup()
        os.environ.pop("SMARTMED_DATA_DIR", None)

    def test_register_and_login_patient(self):
        ok, msg = register_user(
            name="Pat One",
            email="pat1@example.com",
            password="pw123",
            role="patient",
        )
        self.assertTrue(ok, msg)
        ok, msg, user = login_user("pat1@example.com", "pw123")
        self.assertTrue(ok, msg)
        self.assertIsNotNone(user)
        self.assertEqual(user.get("role"), "patient")

    def test_register_duplicate_email(self):
        ok, msg = register_user("User A", "dup@example.com", "x", "patient")
        self.assertTrue(ok, msg)
        ok, msg = register_user("User B", "dup@example.com", "x", "patient")
        self.assertFalse(ok)
        self.assertIn("already exists", msg)

    def test_register_doctor_requires_fields(self):
        ok, msg = register_user("Doc A", "d1@example.com", "x", "doctor")
        self.assertFalse(ok)
        self.assertIn("specialty", msg)


