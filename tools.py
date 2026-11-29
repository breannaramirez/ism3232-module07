# tools.py
# Author: Breanna Ramirez

import database


class LittleCrumbTools:
    """The tools Crumb may use, with safety checks before each request."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for."""
        return [
            self.look_up_order,
            self.check_stock,
            self.request_pickup_change,
            self.check_request,
        ]

    def look_up_order(self, order_id):
        """Look up an order's details, status, and pickup time.

        Args:
            order_id: The bakery order ID, like B100.
        """
        for word in order_id.upper().split():
            order = database.find_order(self.db_file, word.strip("?.!,#"))
            if order is not None:
                return (
                    f"Order {order['order_id']} for {order['customer']} "
                    f"contains {order['item']}, is {order['status']}, "
                    f"and has a pickup time of {order['pickup_time']}."
                )

        return "No order with that ID was found. Order IDs look like B100."

    def check_stock(self, item):
        """Check a bakery product's price and available stock.

        Args:
            item: The product name, like chocolate cupcake box.
        """
        for name in database.product_names(self.db_file):
            if name in item.lower():
                product = database.find_product(self.db_file, name)
                stock = product["stock"]
                price = product["price"]
                return f"We have {stock} of the {name} in stock, at ${price:.2f}."

        return "That bakery product was not found."

    def request_pickup_change(self, order_id, new_value):
        """Ask staff to change an order's pickup time.

        Args:
            order_id: The bakery order ID, like B100.
            new_value: The requested pickup time, like Saturday 2:00 pm.
        """
        order_id = order_id.upper()

        if database.find_order(self.db_file, order_id) is None:
            return "No order with that ID was found. Order IDs look like B100."

        number = database.add_change_request(self.db_file, order_id, new_value)

        return (
            f"Request {number} was sent to staff. The pickup time has not changed yet."
        )

    def check_request(self, number):
        """Check what staff decided about a pickup-time change request.

        Args:
            number: The request number, like 1.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        order_id = request["order_id"]

        if request["status"] == "waiting":
            return f"Request {number} for order {order_id} is waiting for staff."

        return f"Request {number} for order {order_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check each tool request before allowing it to run."""
        if name == "look_up_order":
            order_id = self.clean(arguments, "order_id")

            if order_id == "":
                return "The order ID is missing. Ask the customer for it."

            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."

            return self.look_up_order(order_id)

        if name == "check_stock":
            item = self.clean(arguments, "item")

            if item == "":
                return "The product is missing. Ask the customer which product."

            if not self.customer_said(history, item):
                return "The customer has not given that product name."

            return self.check_stock(item)

        if name == "request_pickup_change":
            order_id = self.clean(arguments, "order_id")
            new_value = self.clean(arguments, "new_value")

            if order_id == "" or new_value == "":
                return "The order ID and the new pickup time are both needed."

            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."

            if not self.customer_said(history, new_value):
                return "The customer has not given that pickup time. Ask them for it."

            return self.request_pickup_change(order_id, new_value)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing. Ask the customer for it."

            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
