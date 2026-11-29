# fallback_model.py
# Author: Jason Nguyen


class FallbackModel:
    """Use a backup model when the main model is unavailable."""

    def __init__(self, primary, fallback):
        self.primary = primary
        self.fallback = fallback

    def decide(self, instructions, history, tools):
        """Try the primary model first, then the fallback."""
        result = self.primary.decide(instructions, history, tools)

        if result is None:
            return self.fallback.decide(instructions, history, tools)

        return result
