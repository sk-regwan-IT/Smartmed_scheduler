Unit: Utilities (`smartmed/utils.py`)

Date: 2025-11-30

Engineers: Ravi Boddu, Kiran Boddu

Source Files Under Test
- `smartmed/utils.py`

Automated Test Code (inputs → expected outputs)
```python
import unittest

from smartmed.utils import is_valid_date, is_valid_time, generate_daily_slots


class TestUtils(unittest.TestCase):
    def test_date_time_validation(self):
        self.assertTrue(is_valid_date("2025-11-01"))
        self.assertFalse(is_valid_date("2025-13-01"))
        self.assertTrue(is_valid_time("09:00"))
        self.assertFalse(is_valid_time("9:0"))

    def test_generate_slots(self):
        slots = generate_daily_slots()
        # from 09:00 to 17:00, 30-min slots -> 16 slots
        self.assertEqual(len(slots), 16)
        self.assertEqual(slots[0], "09:00")
        self.assertEqual(slots[-1], "16:30")


if __name__ == "__main__":
    unittest.main()
```

Actual Outputs
- All assertions pass locally; validation and slot generation behave as expected.

Test Methodology
- Black-box boundary and equivalence tests on parsers and generator.


