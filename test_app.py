import os
import tempfile
import unittest

from app import create, leave_days


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()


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

    def test_reject_pending_leave(self):
        self.c.post("/leave/1/decide", data={"decision": "rejected"})
        page = self.c.get("/employees/1").data
        self.assertIn(b"rejected", page)
        self.assertNotIn(b"Approve</button>", page)

    def test_invalid_decision_is_rejected(self):
        self.c.post("/leave/1/decide", data={"decision": "maybe"})
        page = self.c.get("/employees/1").data
        self.assertIn(b"Unknown decision", page)
        self.assertIn(b"pending", page)

    def test_missing_leave_returns_404(self):
        response = self.c.post("/leave/999/decide", data={"decision": "approved"})
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Leave request not found", response.data)

    def test_employee_profile_and_missing_employee(self):
        page = self.c.get("/employees/1").data
        self.assertIn(b"Aline Uwase", page)
        self.assertIn(b"Engineering", page)
        self.assertIn(b"850,000.00", page)
        self.assertIn(b"2026-12-20", page)
        self.assertIn(b"pending", page)
        missing = self.c.get("/employees/999")
        self.assertEqual(missing.status_code, 404)
        self.assertIn(b"Employee not found", missing.data)

    def test_leave_days_handles_reversed_dates(self):
        self.assertEqual(leave_days("2026-12-24", "2026-12-20"), 0)

