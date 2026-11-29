# test_tools.py
# Author: Breanna Ramirez

import database
from tools import LittleCrumbTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return LittleCrumbTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_order_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)

    message = "Is my order B100 ready for pickup?"

    reply = tools.run(
        "look_up_order",
        {"order_id": message},
        customer(message),
    )

    assert "B100" in reply
    assert "preparing" in reply
    assert "Saturday 11:00 am" in reply


def test_check_stock_returns_price_and_quantity(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "check_stock",
        {"item": "chocolate cupcake box"},
        customer("How much is a chocolate cupcake box?"),
    )

    assert "$18.00" in reply
    assert "12" in reply


def test_pickup_change_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_pickup_change",
        {"order_id": "B101", "new_value": "Saturday 2:00 pm"},
        customer("Change order B101 to Saturday 2:00 pm."),
    )

    assert "Request 1" in reply
    assert "sent to staff" in reply

    requests = database.waiting_requests(tools.db_file)

    assert len(requests) == 1
    assert requests[0]["status"] == "waiting"
    assert requests[0]["new_value"] == "Saturday 2:00 pm"

    assert database.find_order(tools.db_file, "B101")["pickup_time"] == (
        "Saturday 12:00 pm"
    )


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "approve_request",
        {"number": "1"},
        customer("Approve request 1."),
    )

    assert "There is no tool named" in reply


def test_missing_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_order",
        {},
        customer("Where is my order?"),
    )

    assert "order ID is missing" in reply


def test_made_up_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_order",
        {"order_id": "B101"},
        customer("Where is B100?"),
    )

    assert "has not given that order ID" in reply


def test_made_up_pickup_time_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_pickup_change",
        {"order_id": "B101", "new_value": "Saturday 5:00 pm"},
        customer("Can I change the pickup time for B101?"),
    )

    assert "has not given that pickup time" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_partial_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_order",
        {"order_id": "B100"},
        customer("Where is order B1000?"),
    )

    assert "has not given that order ID" in reply


def test_check_request_reports_staff_decision(tmp_path):
    tools = make_tools(tmp_path)

    number = database.add_change_request(tools.db_file, "B101", "Saturday 2:00 pm")

    history = customer("What happened to request 1?")

    reply = tools.run(
        "check_request",
        {"number": str(number)},
        history,
    )

    assert "waiting for staff" in reply

    database.approve_request(tools.db_file, number)

    reply = tools.run(
        "check_request",
        {"number": str(number)},
        history,
    )

    assert "approved" in reply
