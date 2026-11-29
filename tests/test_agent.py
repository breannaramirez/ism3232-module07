# test_agent.py
# Author: Breanna Ramirez

import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from settings import INSTRUCTIONS
from tools import LittleCrumbTools


class SilentModel:
    """A model that never has an answer, like Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)

    return SupportChatbot(
        "Crumb",
        INSTRUCTIONS,
        LittleCrumbTools(db_file),
        model,
    )


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_order", {"order_id": "B100"}),
            {"text": "Your order B100 is preparing."},
        ]
    )

    bot = make_bot(tmp_path, model)
    reply = bot.respond("Is my order B100 ready for pickup?")

    assert bot.history[1]["tool_name"] == "look_up_order"
    assert "B100" in bot.history[1]["content"]
    assert "preparing" in bot.history[1]["content"]
    assert reply == "Your order B100 is preparing."


def test_made_up_pickup_time_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_pickup_change",
                {
                    "order_id": "B101",
                    "new_value": "Saturday 5:00 pm",
                },
            ),
            {"text": "What is your requested pickup time?"},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("Please change the pickup time for order B101.")

    assert database.waiting_requests(bot.tools.db_file) == []


def test_valid_pickup_change_waits_for_staff(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_pickup_change",
                {
                    "order_id": "B101",
                    "new_value": "Saturday 2:00 pm",
                },
            ),
            {"text": "Your request is waiting for staff approval."},
        ]
    )

    bot = make_bot(tmp_path, model)

    bot.respond("Change order B101 to Saturday 2:00 pm.")

    requests = database.waiting_requests(bot.tools.db_file)

    assert len(requests) == 1
    assert requests[0]["status"] == "waiting"
    assert requests[0]["new_value"] == "Saturday 2:00 pm"

    order = database.find_order(bot.tools.db_file, "B101")

    assert order["pickup_time"] == "Saturday 12:00 pm"


def test_refund_request_goes_to_staff(tmp_path):
    bot = make_bot(tmp_path, FakeModel([]))

    bot.respond("I want a refund.")

    assert len(bot.history) == 2
    assert database.waiting_requests(bot.tools.db_file) == []


def test_fallback_model_works_without_ollama(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)

    reply = bot.respond("Where is my order B100?")

    assert "B100" in reply
    assert "preparing" in reply


def test_payment_information_is_not_kept_in_history(tmp_path):
    bot = make_bot(tmp_path, FakeModel([]))

    message = "My card number is 4111 1111 1111 1111."
    reply = bot.respond(message)

    assert "human agent" in reply
    assert bot.history[0]["content"] == "[Sensitive message withheld]"
    assert "4111" not in str(bot.history)


def test_handoff_uses_whole_words(tmp_path):
    bot = make_bot(tmp_path, FakeModel([]))

    assert bot.needs_human("I want a refund.")
    assert bot.needs_human("Can I pay by card?")
    assert bot.needs_human("4111 1111 1111 1111")
    assert not bot.needs_human("Do you sell birthday postcards?")
