import os
from unittest import TestCase
from unittest.mock import patch

os.environ.setdefault("FLASK_SECRET_KEY", "test-only-not-a-secret")

from web_app import web_app


class VisitorIsolationTests(TestCase):
    def setUp(self):
        self.client_one = web_app.test_client()
        self.client_two = web_app.test_client()

    @patch("web_app.create_chat_session")
    def test_chat_sessions_are_scoped_to_each_browser(self, create_session):
        create_session.side_effect = lambda visitor_id: f"chat-{visitor_id}"

        chat_one = self.client_one.post("/new-chat").get_json()["session_id"]
        chat_two = self.client_two.post("/new-chat").get_json()["session_id"]

        self.assertNotEqual(chat_one, chat_two)

    @patch("web_app.delete_chat_session", return_value=False)
    @patch("web_app.get_chat_sessions")
    @patch("web_app.create_chat_session")
    def test_other_browser_cannot_open_or_delete_a_chat(
        self,
        create_session,
        get_sessions,
        delete_session,
    ):
        create_session.side_effect = lambda visitor_id: f"chat-{visitor_id}"
        get_sessions.side_effect = lambda visitor_id: [
            {"session_id": f"chat-{visitor_id}"}
        ]

        other_browser_chat = self.client_one.post(
            "/new-chat"
        ).get_json()["session_id"]

        opened = self.client_two.get(f"/history/{other_browser_chat}")
        sent = self.client_two.post(
            "/chat",
            json={
                "message": "This must not be sent.",
                "session_id": other_browser_chat,
            },
        )
        deleted = self.client_two.delete(f"/history/{other_browser_chat}")

        self.assertEqual(opened.status_code, 404)
        self.assertEqual(sent.status_code, 404)
        self.assertEqual(deleted.status_code, 404)
        delete_session.assert_called_once()
