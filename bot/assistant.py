
from bot.gemini_client import generate_ai_response


def process_message(user_id, message, user_name=None):
    """
    Process a user's message using Gemini AI.
    """

    reply = generate_ai_response(message)

    return {
        "type": "ai_response",
        "reply": reply,
        "department": None,
        "ticket": None
    }
