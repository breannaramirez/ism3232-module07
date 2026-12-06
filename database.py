# database.py
# Author: Breanna Ramirez

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_order(db_file, order_id):
    """Return an order with the exact order ID, or None."""
    return query_one(
        db_file,
        "SELECT * FROM orders WHERE order_id = ?",
        (order_id,),
    )


def find_product(db_file, name):
    """Return a product with the exact name, or None."""
    return query_one(
        db_file,
        "SELECT * FROM products WHERE name = ?",
        (name,),
    )


def product_names(db_file):
    """Return a list of all bakery product names."""
    rows = query_all(db_file, "SELECT name FROM products")
    return [row["name"] for row in rows]


def add_change_request(db_file, order_id, new_value):
    """File a pickup-time change request and return its request number."""
    return change(
        db_file,
        """
        INSERT INTO change_requests (order_id, new_value, status)
        VALUES (?, ?, ?)
        """,
        (order_id, new_value, "waiting"),
    )


def find_request(db_file, number):
    """Return a change request by its number, or None."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return all pickup-time change requests waiting for staff."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ? ORDER BY number",
        ("waiting",),
    )


def approve_request(db_file, number):
    """Approve a waiting request and update the order's pickup time."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    if find_order(db_file, request["order_id"]) is None:
        return "No order with that ID was found."

    with sqlite3.connect(db_file) as conn:
        conn.execute(
            "UPDATE orders SET pickup_time = ? WHERE order_id = ?",
            (request["new_value"], request["order_id"]),
        )
        conn.execute(
            "UPDATE change_requests SET status = ? WHERE number = ?",
            ("approved", number),
        )

    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject a waiting request without changing the order."""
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


def all_orders(db_file):
    """Return all bakery orders."""
    return query_all(db_file, "SELECT * FROM orders ORDER BY order_id")


def status_report(db_file):
    """Return how many bakery orders have each status."""
    sql = (
        "SELECT status, COUNT(*) AS orders FROM orders GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def restock(db_file, name, stock):
    """Set how many of one bakery product are in stock."""
    change(db_file, "UPDATE products SET stock = ? WHERE name = ?", (stock, name))


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS products")
    conn.execute("DROP TABLE IF EXISTS orders")
    conn.commit()
    conn.close()
    create_tables(db_file)
