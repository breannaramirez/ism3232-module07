# keyword_model.py
# Author: Breanna Ramirez


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        if any(word in text for word in ["change", "reschedule"]):
            return {"text": "Please contact bakery staff to change your pickup time."}

        if any(word in text for word in ["order", "pickup", "status"]):
            return {
                "tool": "look_up_order",
                "arguments": {"order_id": last["content"]},
            }

        if any(
            word in text for word in ["stock", "price", "available", "cost", "how much"]
        ):
            return {
                "tool": "check_stock",
                "arguments": {"item": last["content"]},
            }

        if "hours" in text or "open" in text or "close" in text:
            return {
                "text": (
                    "We are open Monday through Saturday from "
                    "8:00 am to 6:00 pm and closed on Sundays."
                )
            }

        if "hello" in text or text.strip() == "hi":
            return {"text": "Hello! Welcome to The Little Crumb Bakery."}

        return {
            "text": (
                "I'm not sure how to help with that. "
                "I can check an order or product availability."
            )
        }
