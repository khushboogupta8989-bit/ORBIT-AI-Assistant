
from bot.assistant import process_message


# Test 1: Message with a matching FAQ
print("\n========== FAQ TEST ==========")

faq_result = process_message(
    user_id="TEST_USER_04",
    message="What are the working hours?"
)

print("Type:", faq_result["type"])
print("Reply:", faq_result["reply"])
print("Department:", faq_result["department"])


# Test 2: Message without a matching FAQ
print("\n========== AUTOMATIC TICKET TEST ==========")

ticket_result = process_message(
    user_id="TEST_USER_05",
    message="My monitor displays purple stripes and flickers every few minutes."
)

print("Type:", ticket_result["type"])
print("Reply:", ticket_result["reply"])
print("Department:", ticket_result["department"])


# Test 3: Verify another unknown question
print("\n========== UNKNOWN QUESTION TEST ==========")

unknown_result = process_message(
    user_id="TEST_USER_06",
    message="I need help with something not listed in the FAQs."
)

print("Type:", unknown_result["type"])
print("Reply:", unknown_result["reply"])
