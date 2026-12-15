
import json
import random

from database.db import get_connection
from bot.matcher import find_best_intent
from bot.fallback import get_fallback_response

def get_response(intent_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT intent, category, responses
        FROM chatbot_responses
        WHERE id = ? AND is_active = 1
    """, (intent_id,))

    record = cursor.fetchone()

    conn.close()

    if not record:
        return None

    responses = json.loads(record["responses"])

    if not responses:
        return None

    selected_response = random.choice(responses)

    return {
        "intent": record["intent"],
        "category": record["category"],
        "reply": selected_response
    }


def generate_response(message):

    match = find_best_intent(message)

    if match is None:
        return {
            "intent": None,
            "category": None,
            "reply": get_fallback_response()
        }

    response = get_response(match["id"])

    if response is None:
        return {
            "intent": None,
            "category": None,
            "reply": "Sorry, I couldn't find an active response for that question."
        }

    response["score"] = match["score"]
    response["match_type"] = match["match_type"]

    return response


if __name__ == "__main__":

    test_messages = [
        "Hello",
        "What is Python?",
        "Explain HTML",
        "Thank you",
        "Give me project ideas",
        "Tell me something unknown"
    ]

    print("\n========== RESPONSE ENGINE TEST ==========\n")

    for message in test_messages:

        result = generate_response(message)

        print("User:", message)
        print("Bot:", result["reply"])
        print("Intent:", result["intent"])
        print("Category:", result["category"])

        if result["intent"] is not None:
            print("Score:", round(result["score"], 2))

        print("-" * 50)
