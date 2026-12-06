import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

from app import leave_days


class HrTests(AppCase):
    def test_leave_days_inclusive(self):
        self.assertEqual(leave_days("2026-12-20", "2026-12-24"), 5)
        self.assertEqual(leave_days("bad", "2026-12-24"), 0)

    def test_payroll_total(self):
        self.assertIn(b"2,000,000.00", self.c.get("/").data)

    def test_approve_leave(self):
        self.c.post("/leave/1/decide", data={"decision": "approved"})
        self.assertIn(b"approved", self.c.get("/employees/1").data)

    def test_cannot_decide_twice(self):
        self.c.post("/leave/2/decide", data={"decision": "rejected"})
        self.assertIn(b"already decided", self.c.get("/employees/2").data)
