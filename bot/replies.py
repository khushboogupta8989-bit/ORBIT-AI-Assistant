
def get_auto_reply(message):

    message = message.lower().strip()

    # Greeting intent
    if any(word in message for word in [
        "hello", "hi", "hey", "good morning", "good evening"
    ]):
        return "Hello! 👋 How can I help you today?"

    # Working hours intent
    elif any(word in message for word in [
        "working hours", "office timings", "office time",
        "office open", "office start", "working time"
    ]):
        return "Our working hours are 9 AM to 6 PM, Monday to Friday."

    # Leave intent
    elif any(word in message for word in [
        "leave policy", "apply for leave", "holiday",
        "sick leave", "leave application"
    ]):
        return "For leave-related queries, please contact the HR department."

    # Technical support intent
    elif any(word in message for word in [
        "technical issue", "system problem", "not working",
        "login problem", "error"
    ]):
        return "Please share your technical issue with the support team."

    # Thank you intent
    elif any(word in message for word in [
        "thank you", "thanks", "thankyou"
    ]):
        return "You're welcome! 😊 Happy to help."

    # Unknown query
    else:
        return (
            "Sorry, I couldn't find an answer to your question. "
            "I'll forward this for further assistance."
        )
