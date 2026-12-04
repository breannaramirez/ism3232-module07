# test_database.py
# Author: Breanna Ramirez

import database


def make_db(tmp_path):
    """Create a fresh database for each test."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)

    assert len(database.all_orders(db_file)) == 6
    assert len(database.product_names(db_file)) == 6
    assert database.waiting_requests(db_file) == []


def test_find_order_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    order = database.find_order(db_file, "B100")

    assert order["status"] == "preparing"
    assert order["pickup_time"] == "Saturday 11:00 am"
    assert database.find_order(db_file, "B10") is None
    assert database.find_order(db_file, "B999") is None


def test_sql_in_an_order_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    assert database.find_order(db_file, "B100' OR '1'='1") is None
    assert len(database.all_orders(db_file)) == 6


def test_find_product_returns_correct_information(tmp_path):
    db_file = make_db(tmp_path)

    product = database.find_product(db_file, "chocolate cupcake box")

    assert product["price"] == 18.00
    assert product["stock"] == 12
    assert database.find_product(db_file, "pizza") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    first = database.add_change_request(db_file, "B100", "Saturday 2:00 pm")
    second = database.add_change_request(db_file, "B101", "Saturday 3:00 pm")

    assert first == 1
    assert second == 2

    requests = database.waiting_requests(db_file)

    assert len(requests) == 2
    assert requests[0]["status"] == "waiting"
    assert requests[0]["new_value"] == "Saturday 2:00 pm"

    assert database.find_order(db_file, "B100")["pickup_time"] == ("Saturday 11:00 am")


def test_approve_changes_the_pickup_time_once(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "B100", "Saturday 2:00 pm")

    assert database.approve_request(db_file, 1) == "Request 1 approved."

    assert database.find_order(db_file, "B100")["pickup_time"] == ("Saturday 2:00 pm")

    assert database.find_request(db_file, 1)["status"] == "approved"

    assert database.approve_request(db_file, 1) == ("Request 1 is already approved.")

    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "B101", "Saturday 4:00 pm")

    assert database.reject_request(db_file, 1) == "Request 1 rejected."

    assert database.find_order(db_file, "B101")["pickup_time"] == ("Saturday 12:00 pm")

    assert database.find_request(db_file, 1)["status"] == "rejected"

    assert database.approve_request(db_file, 1) == ("Request 1 is already rejected.")

    assert database.waiting_requests(db_file) == []


def test_status_report_counts_orders(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "completed", "orders": 1},
        {"status": "pending", "orders": 1},
        {"status": "preparing", "orders": 2},
        {"status": "ready", "orders": 2},
    ]


def test_restock(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "chocolate cupcake box", 25)
    assert database.find_product(db_file, "chocolate cupcake box")["stock"] == 25


def test_restock_leaves_other_products_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "chocolate cupcake box", 25)
    assert database.find_product(db_file, "chocolate cupcake box")["stock"] == 25
    assert database.find_product(db_file, "strawberry cheesecake")["stock"] == 5
