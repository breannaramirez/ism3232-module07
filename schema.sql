
-- The Little Crumb Bakery
-- Database schema for orders, products, and pickup change requests.

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    item TEXT NOT NULL,
    status TEXT NOT NULL,
    pickup_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    name TEXT PRIMARY KEY,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

-- Sample customer orders

INSERT OR IGNORE INTO orders
(order_id, customer, item, status, pickup_time)
VALUES
    ('B100', 'Emma Lewis', 'chocolate cupcake box', 'preparing', 'Saturday 11:00 am'),
    ('B101', 'Noah Carter', 'strawberry cheesecake', 'pending', 'Saturday 12:00 pm'),
    ('B102', 'Olivia Green', 'chocolate chip cookies', 'ready', 'Friday 3:00 pm'),
    ('B103', 'Liam Parker', 'cinnamon rolls', 'completed', 'Thursday 10:00 am'),
    ('B104', 'Sophia Bennett', 'vanilla cupcake box', 'preparing', 'Saturday 1:00 pm'),
    ('B105', 'Ethan Brooks', 'blueberry muffins', 'ready', 'Friday 4:00 pm');

-- Sample bakery products

INSERT OR IGNORE INTO products
(name, price, stock)
VALUES
    ('chocolate cupcake box', 18.00, 12),
    ('strawberry cheesecake', 32.00, 5),
    ('chocolate chip cookies', 10.00, 20),
    ('cinnamon rolls', 14.00, 8),
    ('vanilla cupcake box', 18.00, 10),
    ('blueberry muffins', 12.00, 15);

-- change_requests intentionally starts empty.
-- Customer requests will be added by the chatbot in Week 14.
