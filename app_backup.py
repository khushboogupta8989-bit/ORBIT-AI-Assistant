
# import os
# import re
# from dotenv import load_dotenv
# from slack_bolt import App
# from slack_bolt.adapter.socket_mode import SocketModeHandler

# from database.db import (
#     create_database,
#     save_conversation,
#     mark_event_processed
# )

# from bot.assistant import process_message


# load_dotenv()

# bot_token = os.getenv("SLACK_BOT_TOKEN")
# app_token = os.getenv("SLACK_APP_TOKEN")

# if not bot_token or not app_token:
#     raise ValueError("Slack tokens are missing. Check your .env file.")

# app = App(token=bot_token)


# @app.event("app_mention")
# def handle_mention(event, body, say, logger):

#     try:
#         # Prevent duplicate event processing
#         event_id = body.get("event_id")

#         if event_id and not mark_event_processed(event_id):
#             logger.info("Duplicate event ignored.")
#             return

#         # Remove Slack bot mentions
#         raw_message = event.get("text", "")
#         message = re.sub(r"<@[^>]+>", "", raw_message).strip()

#         user_id = event.get("user", "unknown")
#         channel_id = event.get("channel")
#         thread_ts = event.get("ts")

#         # Handle empty messages
#         if not message:
#             reply = "Hello! Please tell me how I can help you."
#         else:
#             # Generate AI response
#             result = process_message(
#                 user_id=user_id,
#                 message=message
#             )

#             reply = result["reply"]

#             # Save conversation
#             save_conversation(
#                 user_id=user_id,
#                 message=message,
#                 reply=reply,
#                 channel_id=channel_id,
#                 ticket_id=None
#             )

#         # Send reply in Slack thread
#         say(text=reply, thread_ts=thread_ts)

#         logger.info("Message processed successfully.")

#     except Exception:
#         logger.exception("Error handling Slack message.")
#         say(
#             text="Sorry! Something went wrong while processing your message.",
#             thread_ts=event.get("ts")
#         )


# if __name__ == "__main__":

#     create_database()

#     print("Starting Slack Auto Reply Bot...")

#     handler = SocketModeHandler(app, app_token)

#     print("Bot is ready and listening for messages!")

#     handler.start()
