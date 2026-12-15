import re
from database.db import get_all_faqs


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text):
    return set(normalize_text(text).split())


def calculate_score(message, faq):
    message_clean = normalize_text(message)
    question_clean = normalize_text(faq["question"])

    keywords = [
        normalize_text(keyword)
        for keyword in (faq.get("keywords") or "").split(",")
        if keyword.strip()
    ]

    # 1. Exact match
    if message_clean == question_clean:
        return 1.0

    # 2. Phrase match
    phrases = [question_clean] + keywords

    for phrase in phrases:
        if phrase and phrase in message_clean:
            return 0.95

    # 3. Word-based matching
    message_words = tokenize(message)
    faq_words = tokenize(faq["question"])

    for keyword in keywords:
        faq_words.update(tokenize(keyword))

    # Remove common words which don't help identify the topic
    common_words = {
        "how", "what", "when", "where", "why", "who",
        "is", "are", "am", "do", "does", "did",
        "i", "me", "my", "we", "our", "you", "your",
        "the", "a", "an", "to", "for", "of", "in",
        "on", "at", "and", "or", "can", "could",
        "please", "tell", "about", "want", "need"
    }

    message_words -= common_words
    faq_words -= common_words

    if not message_words or not faq_words:
        return 0.0

    matched_words = message_words.intersection(faq_words)

    if not matched_words:
        return 0.0

    coverage = len(matched_words) / len(faq_words)
    relevance = len(matched_words) / len(message_words)

    score = (coverage * 0.6) + (relevance * 0.4)

    return round(score, 2)


def find_best_faq(message, threshold=0.45):
    faqs = get_all_faqs()

    best_faq = None
    best_score = 0

    for faq in faqs:
        score = calculate_score(message, faq)

        if score > best_score:
            best_score = score
            best_faq = faq

    if best_faq and best_score >= threshold:
        return {
            "question": best_faq["question"],
            "answer": best_faq["answer"],
            "department": best_faq["department"],
            "score": best_score
        }

    return None