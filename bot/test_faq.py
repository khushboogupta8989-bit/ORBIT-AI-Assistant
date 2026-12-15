from bot.faq import find_best_faq

test_messages = [
    "What are the working hours?",
    "Tell me the office timings",
    "When does the office open?",
    "I need to apply for sick leave",
    "My login is not working",
    "How can I change my password?",
    "Where is HR?",
    "I need to raise a support ticket",
    "Thank you so much",
    "Can you tell me about Python classes?"
]

for message in test_messages:

    result = find_best_faq(message)

    print("\nUser:", message)

    if result:
        print("Matched FAQ:", result["question"])
        print("Department:", result["department"])
        print("Match score:", result["score"])
        print("Reply:", result["answer"])
    else:
        print("No FAQ matched — fallback needed.")