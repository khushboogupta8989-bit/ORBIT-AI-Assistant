
import re
import unicodedata


def normalize_message(message):

    if not isinstance(message, str):
        return ""

    # Convert text to lowercase
    message = message.lower()

    # Normalize Unicode characters
    message = unicodedata.normalize("NFKC", message)

    # Remove URLs
    message = re.sub(r"https?://\S+|www\.\S+", " ", message)

    # Keep letters, numbers and spaces
    message = re.sub(r"[^\w\s]", " ", message)

    # Remove underscores
    message = message.replace("_", " ")

    # Remove extra spaces
    message = re.sub(r"\s+", " ", message)

    return message.strip()


def tokenize_message(message):

    # Normalize the message first
    cleaned_message = normalize_message(message)

    # Split message into individual words
    words = cleaned_message.split()

    return words


if __name__ == "__main__":

    test_messages = [
        "HEY BOT!!! Can You Explain Python??? 😊",
        "   What   is HTML???   ",
        "I am NOT understanding this code!",
        "Python_Programming is AMAZING!!!"
    ]

    for message in test_messages:

        print("\nOriginal:", message)
        print("Normalized:", normalize_message(message))
        print("Tokens:", tokenize_message(message))
