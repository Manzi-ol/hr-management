"""People Ops - Employee directory, payroll totals and leave requests"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row
from datetime import date


def leave_days(start, end):
    try:
        a = date.fromisoformat(str(start)[:10])
        b = date.fromisoformat(str(end)[:10])
    except (TypeError, ValueError):
        return 0
    return max(0, (b - a).days + 1)


def payroll_total():
    return 0

SPEC = {'title': 'People Ops', 'subtitle': 'Employee directory, payroll totals and leave requests', 'tables': {'employees': {'label': 'Employees', 'display': 'name', 'columns': {'name': {'label': 'Name', 'type': 'text', 'required': True}, 'department': {'label': 'Department', 'type': 'text', 'required': True}, 'role': {'label': 'Role', 'type': 'text'}, 'salary': {'label': 'Monthly salary', 'type': 'money', 'required': True}, 'hired': {'label': 'Hired', 'type': 'date'}}}, 'leave_requests': {'label': 'Leave requests', 'columns': {'employee_id': {'label': 'Employee', 'type': 'relation', 'relation': 'employees', 'display': 'name'}, 'start': {'label': 'Start', 'type': 'date', 'required': True}, 'end': {'label': 'End', 'type': 'date', 'required': True}, 'reason': {'label': 'Reason', 'type': 'text'}, 'status': {'label': 'Status', 'type': 'select', 'options': ['pending', 'approved', 'rejected']}}}}, 'stats': [{'label': 'Headcount', 'sql': 'SELECT COUNT(*) FROM employees'}, {'label': 'Monthly payroll', 'sql': 'SELECT COALESCE(SUM(salary),0) FROM employees', 'money': True}, {'label': 'Pending leave', 'sql': "SELECT COUNT(*) FROM leave_requests WHERE status='pending'"}], 'seed': {'employees': [{'name': 'Aline Uwase', 'department': 'Engineering', 'role': 'Backend developer', 'salary': 850000, 'hired': '2025-02-01'}, {'name': 'Eric Niyonzima', 'department': 'Sales', 'role': 'Account manager', 'salary': 600000, 'hired': '2025-08-15'}, {'name': 'Claudine Mukamana', 'department': 'Operations', 'role': 'Office lead', 'salary': 550000, 'hired': '2024-11-04'}], 'leave_requests': [{'employee_id': 1, 'start': '2026-12-20', 'end': '2026-12-24', 'reason': 'Family', 'status': 'pending'}, {'employee_id': 2, 'start': '2026-11-02', 'end': '2026-11-03', 'reason': 'Travel', 'status': 'approved'}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/employees/<int:eid>")
    def employee(eid):
        emp = get_row("employees", eid)
        if not emp:
            return page("Not found", "<p>Employee not found.</p>"), 404
        leaves = query("SELECT * FROM leave_requests WHERE employee_id=? ORDER BY start DESC", (eid,))
        body = "<div class='card'><p>%s - %s</p><p>%s RWF / month</p></div>" % (
            kit.esc(emp["department"]), kit.esc(emp["role"] or ""), kit.money(emp["salary"]))
        body += "<h2 style='margin-top:20px'>Leave</h2><table><thead><tr><th>Start</th><th>End</th><th>Days</th><th>Status</th><th></th></tr></thead><tbody>"
        for l in leaves:
            action = ""
            if l["status"] == "pending":
                action = ("<form class='inline' method='post' action='/leave/%d/decide'><input type='hidden' name='decision' value='approved'>"
                          "<button class='btn'>Approve</button></form> "
                          "<form class='inline' method='post' action='/leave/%d/decide'><input type='hidden' name='decision' value='rejected'>"
                          "<button class='btn danger'>Reject</button></form>") % (l["id"], l["id"])
            body += "<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>" % (
                kit.esc(l["start"]), kit.esc(l["end"]), leave_days(l["start"], l["end"]), kit.esc(l["status"]), action)
        body += "</tbody></table>"
        return page(emp["name"], body, "Employee profile")


    @app.route("/leave/<int:lid>/decide", methods=["POST"])
    def decide(lid):
        leave = get_row("leave_requests", lid)
        if not leave:
            return page("Not found", "<p>Leave request not found.</p>"), 404
        decision = request.form.get("decision")
        if decision not in ("approved", "rejected"):
            flash("Unknown decision.", "error")
        elif leave["status"] != "pending":
            flash("This request was already decided.", "error")
        else:
            execute("UPDATE leave_requests SET status=? WHERE id=?", (decision, lid))
            flash("Leave %s." % decision, "success")
        return redirect("/employees/%d" % leave["employee_id"])
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
