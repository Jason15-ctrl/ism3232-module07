# test_agent.py
# Author: Jason Nguyen

import database
from agent import SupportChatbot
from fake_model import FakeModel
from settings import INSTRUCTIONS
from tools import NailSalonTools


def make_bot(tmp_path, decisions):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)

    return SupportChatbot(
        "Lily",
        INSTRUCTIONS,
        NailSalonTools(db_file),
        FakeModel(decisions),
    )


def test_service_lookup(tmp_path):
    bot = make_bot(
        tmp_path,
        [
            {
                "tool": "check_service",
                "arguments": {"service": "pedicure"},
            },
            {"text": "A pedicure costs $35.00."},
        ],
    )

    reply = bot.respond("How much is a pedicure?")

    assert "$35.00" in reply
    assert "$35.00" in bot.history[1]["content"]


def test_appointment_lookup(tmp_path):
    bot = make_bot(
        tmp_path,
        [
            {
                "tool": "look_up_appointment",
                "arguments": {"appointment_id": "N100"},
            },
            {"text": "Your appointment is confirmed."},
        ],
    )

    reply = bot.respond("Can you check appointment N100?")

    assert "confirmed" in reply
    assert "N100" in bot.history[1]["content"]


def test_invented_change_is_refused(tmp_path):
    bot = make_bot(
        tmp_path,
        [
            {
                "tool": "request_appointment_change",
                "arguments": {
                    "appointment_id": "N100",
                    "new_time": "2026-12-05 14:00",
                },
            },
            {"text": "Please provide your appointment ID."},
        ],
    )

    bot.respond("Can I change my appointment?")

    assert "has not given" in bot.history[1]["content"]
    assert database.waiting_requests(bot.tools.db_file) == []


def test_complaint_handoff(tmp_path):
    bot = make_bot(tmp_path, [])

    reply = bot.respond("I have a complaint about my service.")

    assert "human agent" in reply
    assert len(bot.history) == 2


def test_appointment_change_waits(tmp_path):
    bot = make_bot(
        tmp_path,
        [
            {
                "tool": "request_appointment_change",
                "arguments": {
                    "appointment_id": "N100",
                    "new_time": "2026-12-05 14:00",
                },
            },
            {"text": "Your request is waiting for staff approval."},
        ],
    )

    reply = bot.respond("Move N100 to 2026-12-05 14:00")

    assert "waiting" in reply
    assert len(database.waiting_requests(bot.tools.db_file)) == 1

    appointment = database.find_appointment(bot.tools.db_file, "N100")

    assert appointment["appointment_time"] == "2026-12-01 10:00"
