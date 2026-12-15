
import sqlite3
from pathlib import Path
from uuid import uuid4

# Keep database path independent of terminal location
DB_PATH = Path(__file__).resolve().parent / "bot.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# ==========================================
# DATABASE CREATION
# ==========================================

def create_database():
    connection = get_connection()

    try:
        connection.executescript("""

            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                user_message TEXT,
                bot_reply TEXT,
                channel_id TEXT,
                ticket_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                keywords TEXT,
                department TEXT DEFAULT 'General',
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id TEXT UNIQUE NOT NULL,
                user_id TEXT NOT NULL,
                user_name TEXT,
                message TEXT NOT NULL,
                department TEXT DEFAULT 'General',
                priority TEXT DEFAULT 'Normal',
                status TEXT DEFAULT 'Open',
                assigned_to TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS processed_events (
                event_id TEXT PRIMARY KEY,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_ticket_status
            ON tickets(status);

            CREATE INDEX IF NOT EXISTS idx_ticket_department
            ON tickets(department);

            CREATE INDEX IF NOT EXISTS idx_conversation_user
            ON conversations(user_id);

            CREATE INDEX IF NOT EXISTS idx_faq_department
            ON faqs(department);

        """)

        # Safely upgrade existing conversations table
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(conversations)"
            ).fetchall()
        }

        if "session_id" not in columns:
            connection.execute(
                "ALTER TABLE conversations ADD COLUMN session_id TEXT"
            )

        if "channel_id" not in columns:
            connection.execute(
                "ALTER TABLE conversations ADD COLUMN channel_id TEXT"
            )

        if "ticket_id" not in columns:
            connection.execute(
                "ALTER TABLE conversations ADD COLUMN ticket_id TEXT"
            )

        connection.commit()

    finally:
        connection.close()


# ==========================================
# CHAT SESSION FUNCTIONS
# ==========================================

def create_chat_session(user_id, title="New Chat"):
    session_id = str(uuid4())

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO chat_sessions (session_id, user_id, title)
            VALUES (?, ?, ?)
        """, (session_id, user_id, title))

        connection.commit()
        return session_id

    finally:
        connection.close()


def get_chat_sessions(user_id):
    connection = get_connection()

    try:
        sessions = connection.execute("""
            SELECT session_id, title, created_at, updated_at
            FROM chat_sessions
            WHERE user_id = ?
            ORDER BY updated_at DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in sessions]

    finally:
        connection.close()


def get_chat_messages(user_id, session_id):
    connection = get_connection()

    try:
        messages = connection.execute("""
            SELECT id, user_message, bot_reply, created_at
            FROM conversations
            WHERE user_id = ? AND session_id = ?
            ORDER BY id ASC
        """, (user_id, session_id)).fetchall()

        return [dict(row) for row in messages]

    finally:
        connection.close()


def delete_chat_session(user_id, session_id):
    connection = get_connection()

    try:
        connection.execute("""
            DELETE FROM conversations
            WHERE user_id = ? AND session_id = ?
        """, (user_id, session_id))

        cursor = connection.execute("""
            DELETE FROM chat_sessions
            WHERE user_id = ? AND session_id = ?
        """, (user_id, session_id))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


# ==========================================
# SAVE CONVERSATION
# ==========================================

def save_conversation(
    user_id,
    message,
    reply,
    channel_id=None,
    ticket_id=None,
    session_id=None
):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO conversations
            (user_id, user_message, bot_reply,
             channel_id, ticket_id, session_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            message,
            reply,
            channel_id,
            ticket_id,
            session_id
        ))

        # Update chat title and last activity
        if session_id:
            connection.execute("""
                UPDATE chat_sessions
                SET title = CASE
                    WHEN title = 'New Chat' THEN ?
                    ELSE title
                END,
                updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ? AND session_id = ?
            """, (
                message[:40],
                user_id,
                session_id
            ))

        connection.commit()

    finally:
        connection.close()


# ==========================================
# TICKET FUNCTIONS
# ==========================================

def create_ticket(
    user_id,
    message,
    user_name=None,
    department="General",
    priority="Normal"
):
    ticket_id = "TKT-" + uuid4().hex[:8].upper()

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO tickets
            (ticket_id, user_id, user_name, message, department, priority)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            ticket_id,
            user_id,
            user_name,
            message,
            department,
            priority
        ))

        connection.commit()
        return ticket_id

    finally:
        connection.close()


def get_ticket(ticket_id):
    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT * FROM tickets
            WHERE ticket_id = ?
        """, (ticket_id,)).fetchone()

        return dict(result) if result else None

    finally:
        connection.close()


def update_ticket_status(ticket_id, status):
    allowed_statuses = [
        "Open", "In Progress", "Resolved", "Closed"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid ticket status")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            UPDATE tickets
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE ticket_id = ?
        """, (status, ticket_id))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


# ==========================================
# FAQ FUNCTIONS
# ==========================================

def add_faq(question, answer, keywords="", department="General"):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO faqs (question, answer, keywords, department)
            VALUES (?, ?, ?, ?)
        """, (question, answer, keywords, department))

        connection.commit()

    finally:
        connection.close()


def get_all_faqs():
    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT * FROM faqs
            WHERE is_active = 1
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


# ==========================================
# SLACK EVENT FUNCTION
# ==========================================

def mark_event_processed(event_id):
    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT OR IGNORE INTO processed_events (event_id)
            VALUES (?)
        """, (event_id,))

        connection.commit()

        return cursor.rowcount == 1

    finally:
        connection.close()


# ==========================================
# USER TICKET FUNCTION
# ==========================================

def get_user_tickets(user_id):
    """Get all tickets belonging to a specific user."""

    connection = get_connection()

    try:
        tickets = connection.execute("""
            SELECT ticket_id, department, priority,
                   status, created_at
            FROM tickets
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()

        return tickets

    finally:
        connection.close()
