"""Integration checks use a disposable database and no external APIs."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.core import database
from backend.core.security import AUTH_COOKIE
from backend.main import app
from backend.services.chat_memory import COOKIE


class AccountTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(database, "DB_PATH", Path(tmp.name) / "test.sqlite3"))
        self.browser = self.enterContext(TestClient(app))
        self.login = {"email": "alex@example.org", "password": "fictional-test-pass"}
        self.signup = {**self.login, "first_name": "Alexandra", "last_name": "Test",
                       "preferred_name": "Alex"}

    def register(self):
        response = self.browser.post("/api/auth/register", json=self.signup)
        self.assertEqual(response.status_code, 201, response.text)
        self.assertNotIn("password", response.text)
        return response

    def me(self):
        return self.browser.get("/api/auth/me").json()["user"]

    def test_registration_and_storage(self):
        self.assertIsNone(self.me())
        result = self.register()
        self.assertIn("httponly", result.headers["set-cookie"].lower())
        self.assertEqual(self.me()["preferred_name"], "Alex")
        with database.connect() as db:
            encoded = db.execute("SELECT password_hash FROM users").fetchone()[0]
            digest = db.execute("SELECT token_hash FROM sessions").fetchone()[0]
        self.assertTrue(encoded.startswith("$argon2id$"))
        self.assertNotIn(self.login["password"], encoded)
        self.assertNotEqual(self.browser.cookies[AUTH_COOKIE], digest)

    def test_duplicate_and_invalid_inputs(self):
        self.register()
        data = {**self.signup, "email": " ALEX@example.org "}
        self.assertEqual(self.browser.post("/api/auth/register", json=data).status_code, 409)
        bad = self.browser.post("/api/auth/register", json={**data, "password": "short"})
        self.assertEqual(bad.status_code, 422)
        self.assertNotIn("short", bad.text)
        self.assertEqual(self.browser.post("/api/auth/login",
                         json={**self.login, "password": "invalid-pass"}).status_code, 401)

    def test_rotation_logout_and_expiry(self):
        self.register()
        old = self.browser.cookies[AUTH_COOKIE]
        self.assertEqual(self.browser.post("/api/auth/logout").status_code, 200)
        self.assertIsNone(self.me())
        self.browser.cookies.set(AUTH_COOKIE, old)
        self.assertIsNone(self.me())
        self.browser.cookies.clear()
        self.assertEqual(self.browser.post("/api/auth/login", json=self.login).status_code, 200)
        self.assertNotEqual(self.browser.cookies[AUTH_COOKIE], old)
        with database.connect() as db:
            db.execute("UPDATE sessions SET expires_at=0")
        self.assertIsNone(self.me())

    def test_guest_and_private_history(self):
        base = "backend.services.chatbot_service."
        history = "/api/chat/history"
        with patch(base + "detect_intent", return_value={}), patch(
            base + "generate_response", return_value="Sample"
        ):
            self.browser.post("/api/chat", json={"message": "Guest"})
            self.register()
            self.assertEqual(self.browser.get(history).json()["turns"], [])
            self.browser.post("/api/chat", json={"message": "Private"})
            self.assertEqual(len(self.browser.get(history).json()["turns"]), 1)
            with TestClient(app) as other:
                other.cookies.set(COOKIE, self.browser.cookies[COOKIE])
                self.assertEqual(other.get(history).json()["turns"], [])
            self.browser.post("/api/auth/logout")
            self.assertEqual(self.browser.get(history).json()["turns"], [])

    def test_cross_origin_rejection(self):
        result = self.browser.post("/api/auth/register", json=self.signup,
                                   headers={"Origin": "https://other.example"})
        self.assertEqual(result.status_code, 403)
