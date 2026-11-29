# main.py
# Author: Breanna Ramirez

from agent import SupportChatbot
from database import (
    all_orders,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import LittleCrumbTools


def main():
    create_tables(DB_FILE)

    tools = LittleCrumbTools(DB_FILE)
    model = FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )

    bot = SupportChatbot(
        "Crumb",
        INSTRUCTIONS,
        tools,
        model,
    )

    print("\nWelcome to The Little Crumb Bakery!")
    print("Crumb is here to help you.")
    print("Type 'quit' to end the customer conversation.\n")

    while True:
        message = input("You: ").strip()

        if message.lower() == "quit":
            break

        if message == "":
            continue

        reply = bot.respond(message)
        print(f"Crumb: {reply}\n")

    print(f"\nConversation history: {len(bot.history)} messages.")

    print("\n--- Staff Review ---")

    requests = waiting_requests(DB_FILE)

    if not requests:
        print("There are no pickup-time change requests waiting.")

    for request in requests:
        number = request["number"]

        print(f"\nRequest {number}")
        print(f"Order: {request['order_id']}")
        print(f"Requested pickup time: {request['new_value']}")

        decision = input("Approve this request? (yes/no/skip): ")
        decision = decision.strip().lower()

        if decision == "yes":
            print(approve_request(DB_FILE, number))
        elif decision == "no":
            print(reject_request(DB_FILE, number))
        else:
            print(f"Request {number} is still waiting.")

    print("\n--- Current Orders ---")

    for order in all_orders(DB_FILE):
        print(f"{order['order_id']}: {order['pickup_time']}")

    print("\nThe Little Crumb Bakery is now closed for this session.")


if __name__ == "__main__":
    main()
