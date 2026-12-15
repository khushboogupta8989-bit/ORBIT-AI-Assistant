
from bot.tickets import (
    create_support_ticket,
    get_my_tickets,
    format_my_tickets
)


user_id = "MY_TICKETS_TEST_USER"

# Create two tickets for the same user
create_support_ticket(
    user_id,
    "My laptop is not working."
)

create_support_ticket(
    user_id,
    "My monitor is flickering."
)

# Create a ticket for another user
create_support_ticket(
    "ANOTHER_TEST_USER",
    "My printer has an error."
)

# Retrieve only the first user's tickets
tickets = get_my_tickets(user_id)

print("\n========== MY TICKETS TEST ==========")

print("Total tickets:", len(tickets))
print(format_my_tickets(tickets))

# Verify privacy
print("\n========== PRIVACY VERIFICATION ==========")

if len(tickets) == 2:
    print("PASS: Only the user's two tickets were retrieved.")
else:
    print("FAIL: Unexpected ticket count.")
