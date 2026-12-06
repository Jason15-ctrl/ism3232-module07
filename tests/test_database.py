# test_database.py
# Author: Jason Nguyen

import database


def make_db(tmp_path):
    """Create a fresh database for each test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)

    assert len(database.all_appointments(db_file)) == 5
    assert len(database.service_names(db_file)) == 5


def test_find_appointment_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    appointment = database.find_appointment(db_file, "N100")

    assert appointment["status"] == "confirmed"
    assert database.find_appointment(db_file, "N999") is None
    assert database.find_appointment(db_file, "N10") is None


def test_sql_in_appointment_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    result = database.find_appointment(db_file, "N100' OR '1'='1")

    assert result is None


def test_find_service(tmp_path):
    db_file = make_db(tmp_path)

    service = database.find_service(db_file, "pedicure")

    assert service["price"] == 35.00
    assert service["duration_minutes"] == 45


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    number = database.add_change_request(db_file, "N100", "2026-12-05 14:00")

    assert number == 1
    assert database.find_request(db_file, number)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1

    appointment = database.find_appointment(db_file, "N100")
    assert appointment["appointment_time"] == "2026-12-01 10:00"


def test_approve_changes_appointment_once(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "N100", "2026-12-05 14:00")

    assert database.approve_request(db_file, 1) == "Request 1 approved."

    appointment = database.find_appointment(db_file, "N100")

    assert appointment["appointment_time"] == "2026-12-05 14:00"
    assert database.approve_request(db_file, 1) == ("Request 1 is already approved.")
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "N100", "2026-12-05 14:00")

    assert database.reject_request(db_file, 1) == "Request 1 rejected."

    appointment = database.find_appointment(db_file, "N100")

    assert appointment["appointment_time"] == "2026-12-01 10:00"
    assert database.approve_request(db_file, 1) == ("Request 1 is already rejected.")
    assert database.waiting_requests(db_file) == []


def test_appointment_status_report(tmp_path):
    db_file = make_db(tmp_path)
    report = database.appointment_status_report(db_file)
    assert report == [
        {"status": "confirmed", "appointments": 4},
        {"status": "pending", "appointments": 1},
    ]


def test_set_service_price(tmp_path):
    db_file = make_db(tmp_path)
    database.set_service_price(db_file, "manicure", 25.00)
    assert database.find_service(db_file, "manicure")["price"] == 25.00


def test_set_service_price_leaves_other_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.set_service_price(db_file, "manicure", 25.00)
    assert database.find_service(db_file, "pedicure")["price"] == 35.00
