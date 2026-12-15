
from flask import Flask, render_template, request, jsonify

from bot.assistant import process_message

from database.db import (
    create_database,
    save_conversation,
    create_chat_session,
    get_chat_sessions,
    get_chat_messages,
    delete_chat_session
)

web_app = Flask(__name__)

USER_ID = "website_user"


# ==========================================
# HOME PAGE
# ==========================================

@web_app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# CREATE NEW CHAT
# ==========================================

@web_app.route("/new-chat", methods=["POST"])
def new_chat():
    try:
        session_id = create_chat_session(USER_ID)

        return jsonify({
            "success": True,
            "session_id": session_id
        })

    except Exception as error:
        print("New Chat Error:", error)

        return jsonify({
            "error": "Unable to create a new chat."
        }), 500


# ==========================================
# SEND CHAT MESSAGE
# ==========================================

@web_app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    message = (data.get("message") or "").strip()
    session_id = (data.get("session_id") or "").strip()

    if not message:
        return jsonify({
            "error": "Please enter a message."
        }), 400

    try:
        # Create a session if one was not supplied
        if not session_id:
            session_id = create_chat_session(USER_ID)

        # Verify that the session belongs to this website user
        sessions = get_chat_sessions(USER_ID)

        if not any(s["session_id"] == session_id for s in sessions):
            return jsonify({
                "error": "Invalid chat session. Please start a new chat."
            }), 404

        result = process_message(
            user_id=USER_ID,
            message=message
        )

        reply = result["reply"]

        save_conversation(
            user_id=USER_ID,
            message=message,
            reply=reply,
            channel_id="website",
            ticket_id=None,
            session_id=session_id
        )

        return jsonify({
            "reply": reply,
            "session_id": session_id
        })

    except Exception as error:
        print("Website Chat Error:", error)

        return jsonify({
            "error": "Something went wrong. Please try again."
        }), 500


# ==========================================
# GET CHAT HISTORY
# ==========================================

@web_app.route("/history", methods=["GET"])
def history():

    try:
        sessions = get_chat_sessions(USER_ID)

        return jsonify({
            "success": True,
            "sessions": sessions
        })

    except Exception as error:
        print("Chat History Error:", error)

        return jsonify({
            "error": "Unable to load chat history."
        }), 500


# ==========================================
# OPEN OLD CHAT
# ==========================================

@web_app.route("/history/<session_id>", methods=["GET"])
def open_chat(session_id):

    try:
        # Check that this session belongs to the website user
        sessions = get_chat_sessions(USER_ID)

        if not any(s["session_id"] == session_id for s in sessions):
            return jsonify({
                "error": "Chat not found."
            }), 404

        messages = get_chat_messages(USER_ID, session_id)

        return jsonify({
            "success": True,
            "session_id": session_id,
            "messages": messages
        })

    except Exception as error:
        print("Open Chat Error:", error)

        return jsonify({
            "error": "Unable to open this conversation."
        }), 500


# ==========================================
# DELETE CHAT
# ==========================================

@web_app.route("/history/<session_id>", methods=["DELETE"])
def remove_chat(session_id):

    try:
        deleted = delete_chat_session(USER_ID, session_id)

        if not deleted:
            return jsonify({
                "error": "Chat not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Chat deleted successfully."
        })

    except Exception as error:
        print("Delete Chat Error:", error)

        return jsonify({
            "error": "Unable to delete this chat."
        }), 500


# ==========================================
# RUN WEBSITE
# ==========================================

if __name__ == "__main__":
    create_database()

    print("Starting AI Chatbot Website...")

    web_app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
