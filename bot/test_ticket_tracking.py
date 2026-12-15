
from bot.tickets import (
    create_support_ticket,
    get_user_ticket,
    format_ticket_details
)


# Create a ticket for a test user
user_id = "TRACK_TEST_USER"

created_ticket = create_support_ticket(
    user_id=user_id,
    message="My computer is showing a technical error."
)

ticket_id = created_ticket["ticket_id"]


# Test 1: Track own ticket
print("\n========== OWN TICKET TEST ==========")

ticket = get_user_ticket(ticket_id, user_id)

if ticket:
    print(format_ticket_details(ticket))
else:
    print("Ticket not found.")


# Test 2: Try accessing another user's ticket
print("\n========== PRIVACY TEST ==========")

other_user_ticket = get_user_ticket(
    ticket_id,
    "DIFFERENT_USER"
)

print(
    "Access denied successfully."
    if other_user_ticket is None
    else "Privacy check failed!"
)


# Test 3: Invalid ticket ID
print("\n========== INVALID TICKET TEST ==========")

invalid_ticket = get_user_ticket(
    "TKT-INVALID123",
    user_id
)

print(
    "Invalid ticket handled successfully."
    if invalid_ticket is None
    else "Unexpected ticket found!"
)
