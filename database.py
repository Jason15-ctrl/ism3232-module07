# database.py
# Author: Jason Nguyen

import sqlite3


def query_all(db_file, sql, values=()):
    """Return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Return the first row or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE and save it."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create tables and sample rows."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_service(db_file, name):
    """Find a service by its name."""
    return query_one(
        db_file,
        "SELECT * FROM services WHERE name = ?",
        (name,),
    )


def service_names(db_file):
    """Return all service names."""
    rows = query_all(db_file, "SELECT name FROM services")
    return [row["name"] for row in rows]


def find_appointment(db_file, appointment_id):
    """Find an appointment by its exact ID."""
    return query_one(
        db_file,
        "SELECT * FROM appointments WHERE appointment_id = ?",
        (appointment_id,),
    )


def add_change_request(db_file, appointment_id, new_time):
    """Submit an appointment change for staff approval."""
    return change(
        db_file,
        "INSERT INTO change_requests (appointment_id, new_time) VALUES (?, ?)",
        (appointment_id, new_time),
    )


def find_request(db_file, number):
    """Find a change request by its number."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return requests waiting for staff approval."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ?",
        ("waiting",),
    )


def approve_request(db_file, number):
    """Approve a request and update the appointment."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    conn = sqlite3.connect(db_file)

    with conn:
        conn.execute(
            "UPDATE appointments SET appointment_time = ? WHERE appointment_id = ?",
            (request["new_time"], request["appointment_id"]),
        )
        conn.execute(
            "UPDATE change_requests SET status = ? WHERE number = ?",
            ("approved", number),
        )

    conn.close()
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject a request without changing the appointment."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )

    return f"Request {number} rejected."


def all_appointments(db_file):
    """Return all appointments."""
    return query_all(
        db_file,
        "SELECT * FROM appointments ORDER BY appointment_id",
    )


def appointment_status_report(db_file):
    """Return how many appointments have each status."""
    sql = (
        "SELECT status, COUNT(*) AS appointments "
        "FROM appointments GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_service_price(db_file, name, price):
    """Update the price of a salon service."""
    change(
        db_file,
        "UPDATE services SET price = ? WHERE name = ?",
        (price, name),
    )


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS services")
    conn.execute("DROP TABLE IF EXISTS appointments")
    conn.commit()
    conn.close()
    create_tables(db_file)
