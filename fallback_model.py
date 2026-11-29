# fallback_model.py
# Author: Breanna Ramirez


class FallbackModel:
    """Ask the first model. If it fails, ask the backup model."""

    def __init__(self, first, backup):
        """Remember the two models to ask."""
        self.first = first
        self.backup = backup

    def decide(self, instructions, history, tools):
        """Use the backup model only if the first returns None."""
        decision = self.first.decide(instructions, history, tools)
        if decision is None:
            decision = self.backup.decide(instructions, history, tools)
        return decision
