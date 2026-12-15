
import json

from database.db import get_connection
from database.response_db import create_response_table


def add_response(intent, category, examples, keywords, responses):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO chatbot_responses
        (intent, category, examples, keywords, responses)
        VALUES (?, ?, ?, ?, ?)
    """, (
        intent,
        category,
        json.dumps(examples),
        json.dumps(keywords),
        json.dumps(responses)
    ))

    conn.commit()
    conn.close()


def seed_responses():

    create_response_table()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM chatbot_responses")
    count = cursor.fetchone()[0]

    conn.close()

    if count > 0:
        print("Responses already exist. Skipping insertion.")
        return

    responses_data = [

        {
            "intent": "greeting",
            "category": "conversation",
            "examples": [
                "hello",
                "hi",
                "hey",
                "hey bot",
                "good morning",
                "good evening"
            ],
            "keywords": [
                "hello",
                "hi",
                "hey",
                "morning",
                "evening"
            ],
            "responses": [
                "Hello! How can I help you today?",
                "Hey there! What would you like to know?",
                "Hi! Feel free to ask me anything."
            ]
        },

        {
            "intent": "goodbye",
            "category": "conversation",
            "examples": [
                "bye",
                "goodbye",
                "see you",
                "talk to you later"
            ],
            "keywords": [
                "bye",
                "goodbye",
                "later"
            ],
            "responses": [
                "Goodbye! Have a great day!",
                "See you again! Take care.",
                "Bye! Feel free to come back anytime."
            ]
        },

        {
            "intent": "thanks",
            "category": "conversation",
            "examples": [
                "thank you",
                "thanks",
                "thanks a lot",
                "that was helpful"
            ],
            "keywords": [
                "thanks",
                "thank",
                "helpful"
            ],
            "responses": [
                "You're welcome!",
                "Happy to help!",
                "Anytime! Let me know if you need anything else."
            ]
        },

        {
            "intent": "bot_identity",
            "category": "general",
            "examples": [
                "who are you",
                "what are you",
                "tell me about yourself",
                "what is your name"
            ],
            "keywords": [
                "who are you",
                "your name",
                "about yourself"
            ],
            "responses": [
                "I'm a custom automated chatbot built using Python. I can answer questions using my response database.",
                "I'm your automated chatbot assistant. Ask me a question and I'll try to help!"
            ]
        },

        {
            "intent": "bot_capabilities",
            "category": "general",
            "examples": [
                "what can you do",
                "how can you help me",
                "what do you know",
                "what can i ask you"
            ],
            "keywords": [
                "what can you do",
                "help me",
                "your capabilities"
            ],
            "responses": [
                "I can help with general information, technology, programming, study topics, and suggestions from my response library.",
                "You can ask me about computers, programming, learning, ideas, and other topics I've been configured to support."
            ]
        },

        {
            "intent": "python",
            "category": "technology",
            "examples": [
                "what is python",
                "explain python",
                "tell me about python programming",
                "why is python used"
            ],
            "keywords": [
                "what is python",
                "python programming",
                "python language"
            ],
            "responses": [
                "Python is a high-level programming language known for its readable syntax. It is used in web development, automation, data analysis, and AI.",
                "Python is a popular programming language that helps developers build websites, automate tasks, and work with data."
            ]
        },

        {
            "intent": "html",
            "category": "technology",
            "examples": [
                "what is html",
                "explain html",
                "what is html used for"
            ],
            "keywords": [
                "what is html",
                "html language",
                "html used for"
            ],
            "responses": [
                "HTML stands for HyperText Markup Language. It is used to create the structure of web pages.",
                "HTML provides the basic structure of a website using elements such as headings, paragraphs, images, and links."
            ]
        },

        {
            "intent": "study_tips",
            "category": "education",
            "examples": [
                "give me study tips",
                "how can i study better",
                "how to prepare for exams",
                "help me focus on studies"
            ],
            "keywords": [
                "study tips",
                "study better",
                "prepare for exams",
                "focus on studies"
            ],
            "responses": [
                "Try studying in focused sessions, taking short breaks, making notes, and practising questions regularly.",
                "Create a realistic timetable, set small goals, and revise what you learn every day."
            ]
        },

        {
            "intent": "project_ideas",
            "category": "suggestions",
            "examples": [
                "give me project ideas",
                "suggest some projects",
                "what project should i make",
                "give me programming project ideas"
            ],
            "keywords": [
                "project ideas",
                "suggest projects",
                "programming projects"
            ],
            "responses": [
                "You could build a task manager, expense tracker, quiz application, portfolio website, or weather dashboard.",
                "Some interesting project ideas are a chatbot, library management system, student portal, and personal finance tracker."
            ]
        }

    ]

    for item in responses_data:
        add_response(
            item["intent"],
            item["category"],
            item["examples"],
            item["keywords"],
            item["responses"]
        )

    print("General chatbot responses inserted successfully!")
    print("Total intents added:", len(responses_data))


if __name__ == "__main__":
    seed_responses()
