
from database.db import create_ticket, get_ticket, update_ticket_status
from database.db import get_user_tickets


def detect_department(message):
    """Identify the department based on message keywords."""

    message = message.lower()

    hr_keywords = [
        "leave", "salary", "payroll", "attendance",
        "holiday", "hr", "employee", "joining",
        "resignation", "payslip"
    ]


    it_keywords = [
        "computer", "laptop", "monitor", "screen",
        "display", "blue screen", "flicker",
        "hardware", "software", "wifi", "internet",
        "system", "login", "password", "technical",
        "error", "bug", "printer", "network",
        "installation", "keyboard", "mouse",
        "server", "application", "crash"
    ]


    for keyword in hr_keywords:
        if keyword in message:
            return "HR"

    for keyword in it_keywords:
        if keyword in message:
            return "IT"

    return "General"


def detect_priority(message):
    """Assign priority using rule-based keyword detection."""

    message = message.lower()

    urgent_keywords = [
        "urgent", "critical", "emergency",
        "immediately", "system down"
    ]

    high_keywords = [
        "not working", "unable to work",
        "blocked", "important", "deadline"
    ]

    low_keywords = [
        "suggestion", "feedback", "minor",
        "when possible"
    ]

    if any(word in message for word in urgent_keywords):
        return "Urgent"

    if any(word in message for word in high_keywords):
        return "High"

    if any(word in message for word in low_keywords):
        return "Low"

    return "Normal"


def create_support_ticket(user_id, message, user_name=None):
    """Create and return a support ticket."""

    department = detect_department(message)
    priority = detect_priority(message)

    ticket_id = create_ticket(
        user_id=user_id,
        message=message,
        user_name=user_name,
        department=department,
        priority=priority
    )

    return {
        "ticket_id": ticket_id,
        "department": department,
        "priority": priority,
        "status": "Open",
        "message": message
    }


def track_ticket(ticket_id):
    """Find an existing ticket."""

    return get_ticket(ticket_id)


def change_ticket_status(ticket_id, status):
    """Update the status of an existing ticket."""

    return update_ticket_status(ticket_id, status)


def get_user_ticket(ticket_id, user_id):
    """Return a ticket only if it belongs to the requesting user."""

    ticket = get_ticket(ticket_id)

    if ticket is None:
        return None

    if ticket["user_id"] != user_id:
        return None

    return ticket


def format_ticket_details(ticket):
    """Format ticket information for a Slack reply."""

    return (
        "*Support Ticket Details*\n\n"
        f"*Ticket ID:* {ticket['ticket_id']}\n"
        f"*Department:* {ticket['department']}\n"
        f"*Priority:* {ticket['priority']}\n"
        f"*Status:* {ticket['status']}\n"
        f"*Created:* {ticket['created_at']}"
    )

def get_my_tickets(user_id):
    """Return all tickets belonging to the current user."""

    return get_user_tickets(user_id)


def format_my_tickets(tickets):
    """Format a user's tickets for Slack."""

    if not tickets:
        return "You don't have any support tickets yet."

    reply = "*Your Support Tickets*\n\n"

    for ticket in tickets:
        reply += (
            f"*Ticket ID:* {ticket['ticket_id']}\n"
            f"*Department:* {ticket['department']}\n"
            f"*Priority:* {ticket['priority']}\n"
            f"*Status:* {ticket['status']}\n"
            f"*Created:* {ticket['created_at']}\n\n"
        )

    return reply

