
from database.db import get_connection, add_faq

def seed_faqs():

    connection = get_connection()
    count = connection.execute(
        "SELECT COUNT(*) FROM faqs"
    ).fetchone()[0]
    connection.close()

    if count > 0:
        print("FAQs already exist. No sample data added.")
        return

    sample_faqs = [
        (
            "What are the working hours?",
            "Our demo working hours are 9 AM to 6 PM, Monday to Friday.",
            "working hours, office timings, office time, office hours, timing",
            "General"
        ),
        (
            "How do I apply for leave?",
            "Please contact HR to submit your leave request.",
            "leave, holiday, sick leave, time off, leave application",
            "HR"
        ),
        (
            "How do I report a technical issue?",
            "Please describe your technical issue and contact the IT support team.",
            "technical issue, error, system problem, not working, login problem, IT help",
            "IT"
        ),
        (
            "How can I reset my password?",
            "Please contact IT support for help resetting your password.",
            "forgot password, reset password, password change, login",
            "IT"
        ),
        (
            "Where can I contact HR?",
            "Please contact your HR department for employee-related queries.",
            "HR contact, human resources, employee query, HR help",
            "HR"
        ),
        (
            "How do I create a support ticket?",
            "Describe your problem to the bot. If it cannot answer, it can create a support ticket.",
            "support ticket, create ticket, raise ticket, complaint, request help",
            "General"
        ),
        (
            "Thank you",
            "You're welcome! Happy to help.",
            "thanks, thank you, appreciate it, grateful",
            "General"
        )
    ]

    for faq in sample_faqs:
        add_faq(*faq)

    print(f"Successfully added {len(sample_faqs)} sample FAQs!")

if __name__ == "__main__":
    seed_faqs()