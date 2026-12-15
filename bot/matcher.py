
import json

from database.db import get_connection
from bot.message_processor import normalize_message, tokenize_message


STOP_WORDS = {
    "a", "an", "the", "is", "am", "are",
    "was", "were", "be", "been", "being",
    "what", "which", "who", "when", "where",
    "why", "how", "can", "could", "would",
    "should", "do", "does", "did", "i",
    "you", "me", "my", "your", "please",
    "tell", "explain", "about", "for", "to",
    "of", "and", "in", "on", "it", "this"
}


def get_all_responses():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, intent, category, examples, keywords, responses
        FROM chatbot_responses
        WHERE is_active = 1
    """)

    records = cursor.fetchall()

    conn.close()

    return records


def calculate_match_score(message, examples, keywords):

    normalized_message = normalize_message(message)

    message_words = set(tokenize_message(message))
    important_words = message_words - STOP_WORDS

    best_score = 0
    match_type = None

    for example in examples:

        normalized_example = normalize_message(example)

        if normalized_message == normalized_example:
            return 1.0, "exact"

        if len(normalized_example.split()) == 1:
            if normalized_example in message_words:
                best_score = max(best_score, 0.90)
                match_type = "example word"        

        if (
            len(normalized_example.split()) >= 2
            and normalized_example in normalized_message
        ):
            best_score = max(best_score, 0.95)
            match_type = "phrase"

    keyword_words = set()

    for keyword in keywords:

        normalized_keyword = normalize_message(keyword)

        if not normalized_keyword:
            continue

        if " " in normalized_keyword:

            if normalized_keyword in normalized_message:
                best_score = max(best_score, 0.95)
                match_type = "keyword phrase"

        else:
            keyword_words.add(normalized_keyword)

    matched_words = important_words.intersection(keyword_words)

    if important_words and keyword_words:

        coverage = len(matched_words) / len(keyword_words)
        relevance = len(matched_words) / len(important_words)

        word_score = (coverage * 0.6) + (relevance * 0.4)

        if word_score > best_score:
            best_score = word_score
            match_type = "keyword"

    return best_score, match_type


def find_best_intent(message, threshold=0.65):

    if not normalize_message(message):
        return None

    records = get_all_responses()

    matches = []

    for record in records:

        examples = json.loads(record["examples"])
        keywords = json.loads(record["keywords"])

        score, match_type = calculate_match_score(
            message,
            examples,
            keywords
        )

        if score > 0:
            matches.append({
                "id": record["id"],
                "intent": record["intent"],
                "category": record["category"],
                "score": score,
                "match_type": match_type
            })

    if not matches:
        return None

    matches.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    best_match = matches[0]

    if best_match["score"] < threshold:
        return None

    # Avoid choosing randomly when the top matches are tied.
    if (
        len(matches) > 1
        and best_match["score"] == matches[1]["score"]
        and best_match["intent"] != matches[1]["intent"]
    ):
        return None

    return best_match


if __name__ == "__main__":

    test_messages = [
        "hello",
        "Hey there",
        "What is Python?",
        "Explain HTML",
        "Thank you so much",
        "Give me project ideas",
        "I want to prepare for exams",
        "Tell me something unknown"
    ]

    print("\n========== INTENT MATCHING TEST ==========\n")

    for message in test_messages:

        result = find_best_intent(message)

        print("Message:", message)

        if result:
            print("Intent:", result["intent"])
            print("Category:", result["category"])
            print("Score:", round(result["score"], 2))
            print("Match type:", result["match_type"])
        else:
            print("Intent: No matching intent found")

        print("-" * 45)
