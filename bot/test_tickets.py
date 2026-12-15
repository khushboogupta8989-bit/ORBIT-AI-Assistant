
from bot.tickets import (
    create_support_ticket,
    track_ticket,
    change_ticket_status
)


# Test 1: HR ticket
hr_ticket = create_support_ticket(
    user_id="TEST_USER_01",
    message="I need urgent leave because of a family emergency."
)

print("\nHR TICKET")
print(hr_ticket)


# Test 2: IT ticket
it_ticket = create_support_ticket(
    user_id="TEST_USER_02",
    message="My laptop is not working and I cannot log in."
)

print("\nIT TICKET")
print(it_ticket)


# Test 3: General ticket
general_ticket = create_support_ticket(
    user_id="TEST_USER_03",
    message="I have a suggestion for improving the office."
)

print("\nGENERAL TICKET")
print(general_ticket)


# Test 4: Track ticket
ticket = track_ticket(hr_ticket["ticket_id"])

print("\nTRACKED TICKET")
print(dict(ticket) if ticket else "Ticket not found")


# Test 5: Update ticket status
updated = change_ticket_status(
    hr_ticket["ticket_id"],
    "In Progress"
)

print("\nSTATUS UPDATE")
print("Updated successfully:", updated)


# Test 6: Verify updated ticket
ticket = track_ticket(hr_ticket["ticket_id"])

print("\nFINAL TICKET STATUS")
print(ticket["status"] if ticket else "Ticket not found")

