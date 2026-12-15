
import json

from database.db import get_connection


def get_all_responses():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, intent, category, examples, keywords, responses, is_active
        FROM chatbot_responses
        ORDER BY id
    """)

    records = cursor.fetchall()

    conn.close()

    return records


def display_responses():

    records = get_all_responses()

    if not records:
        print("No chatbot responses found.")
        return

    print("\n========== CHATBOT RESPONSE LIBRARY ==========\n")

    for record in records:

        print("ID:", record["id"])
        print("Intent:", record["intent"])
        print("Category:", record["category"])
        print("Examples:", ", ".join(json.loads(record["examples"])))
        print("Keywords:", ", ".join(json.loads(record["keywords"])))
        print("Responses:")

        for response in json.loads(record["responses"]):
            print("-", response)

        print("Active:", "Yes" if record["is_active"] else "No")
        print("-" * 55)

    print("Total intents:", len(records))


if __name__ == "__main__":
    display_responses()
