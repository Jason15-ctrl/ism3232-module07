# test_tools.py
# Author: Jason Nguyen

import database
from tools import NailSalonTools


def make_tools(tmp_path):
    """Create tools using a fresh test database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return NailSalonTools(db_file)


def customer(text):
    """Create a customer message."""
    return [{"role": "user", "content": text}]


def test_check_service(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "check_service",
        {"service": "How much is a pedicure?"},
        customer("How much is a pedicure?"),
    )

    assert "$35.00" in reply
    assert "45 minutes" in reply


def test_lookup_appointment_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)

    message = "Can you check appointment N100?"

    reply = tools.run(
        "look_up_appointment",
        {"appointment_id": message},
        customer(message),
    )

    assert "N100" in reply
    assert "confirmed" in reply


def test_appointment_change_waits(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_appointment_change",
        {
            "appointment_id": "N100",
            "new_time": "2026-12-05 14:00",
        },
        customer("Move N100 to 2026-12-05 14:00"),
    )

    assert "Request 1" in reply
    assert "has not changed yet" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "delete_appointment",
        {},
        customer("Delete my appointment"),
    )

    assert "There is no tool named" in reply


def test_missing_appointment_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_appointment",
        {},
        customer("Check my appointment"),
    )

    assert "missing" in reply


def test_made_up_appointment_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_appointment",
        {"appointment_id": "N101"},
        customer("Check appointment N100"),
    )

    assert "has not given that appointment ID" in reply


def test_made_up_time_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_appointment_change",
        {
            "appointment_id": "N100",
            "new_time": "2026-12-05 14:00",
        },
        customer("I want to reschedule N100"),
    )

    assert "has not given that new time" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_check_request(tmp_path):
    tools = make_tools(tmp_path)

    database.add_change_request(tools.db_file, "N100", "2026-12-05 14:00")

    reply = tools.run(
        "check_request",
        {"number": "1"},
        customer("Check request 1"),
    )

    assert "waiting for staff" in reply
