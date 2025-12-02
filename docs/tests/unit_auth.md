Unit: Authentication (`smartmed/auth.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/auth.py`
- `smartmed/csv_store.py`

Automated Test Code

```python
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
```

Expected Outputs
- Patient registration and login succeed; duplicate email is rejected; doctor without required fields is rejected.

Actual Outputs
- All assertions pass locally; bcrypt hashing used; duplication prevented; validation enforced.

Test Methodology
- Black-box functional tests on registration and login flows.
- Equivalence classes: valid vs duplicate email, complete vs incomplete doctor data.
- Security: password hashing is not validated by value; success inferred via login.


