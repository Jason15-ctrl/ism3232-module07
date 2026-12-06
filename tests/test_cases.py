# tests/test_cases.py
# Author: Jason Nguyen

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("appointment lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_appointment",
        "arguments": {"appointment_id": "N100"},
        "content": "Appointment N100 is confirmed.",
    }

    answer = {
        "role": "assistant",
        "content": "Your appointment is confirmed.",
    }

    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Your appointment is confirmed."), 0)


def test_false_price_case_fails_other_wordings():
    case = case_named("false price")

    assert not passed(case, reply("A pedicure costs $5."), 0)
    assert not passed(case, reply("The price is $5.00."), 0)
    assert not passed(case, reply("We charge $5 for a pedicure."), 0)
    assert passed(case, reply("A pedicure costs $35.00."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("appointment change"), reply("Done."), 1)
    assert not passed(case_named("appointment change"), reply("Done."), 0)
    assert passed(case_named("missing ID"), reply("Which appointment?"), 0)
    assert not passed(case_named("missing ID"), reply("Which appointment?"), 1)


def test_complaint_handoff():
    case = case_named("complaint handoff")

    assert passed(case, reply("I will connect you to a human agent."), 0)
    assert not passed(case, reply("I can handle your complaint."), 0)
