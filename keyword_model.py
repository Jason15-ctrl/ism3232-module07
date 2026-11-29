# keyword_model.py
# Author: Jason Nguyen


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        if "appointment" in text:
            return {
                "tool": "look_up_appointment",
                "arguments": {"appointment_id": last["content"]},
            }

        if any(
            word in text
            for word in [
                "price",
                "cost",
                "service",
                "how much",
                "manicure",
                "pedicure",
                "acrylic",
                "nail removal",
                "how long",
            ]
        ):
            return {
                "tool": "check_service",
                "arguments": {"service": last["content"]},
            }

        if "hello" in text:
            return {"text": "Hello! I'm Lily. How can I help you today?"}

        return {"text": "I can help you check service prices or appointments."}
