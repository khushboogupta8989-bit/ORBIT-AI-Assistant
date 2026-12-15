
import random


FALLBACK_RESPONSES = [
    "Sorry, I couldn't understand your question. Could you try asking in a different way?",

    "I'm not sure about that yet. You can ask me about technology, programming, study tips, or project ideas.",

    "I couldn't find a suitable answer. Try using different words or asking a more specific question.",

    "I'm still learning to handle more types of questions. Please try another query!",

    "I don't have a matching response for that question right now. Could you rephrase it?"
]


def get_fallback_response():

    return random.choice(FALLBACK_RESPONSES)


if __name__ == "__main__":

    print("========== FALLBACK SYSTEM TEST ==========")

    for i in range(5):

        print(f"{i + 1}. {get_fallback_response()}")
