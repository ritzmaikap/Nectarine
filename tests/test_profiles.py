"""Disposable accounts, mock providers and real SQLite onboarding requests."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.core import database
from backend.main import app

FIELDS = {"hobby": "Cricket", "strength": "Teamwork", "area": "Data engineering",
          "skills": "Python", "goal": "Automate a weekly report", "finish": True}
LOGIN = {"email": "alex@example.org", "password": "test-only-password"}
PROFILE = "/api/profile"


class ProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(database, "DB_PATH", Path(tmp.name) / "test.db"))
        self.client = self.enterContext(TestClient(app))
        self.ai = self.enterContext(patch("backend.services.learner.generate_response"))
        self.ai.return_value = json.dumps({"role": "Data Engineer", "module": "SQL",
                                           "strengths": "Teamwork helps you spot mistakes when reviewing a report together.",
                                           "guidance": "Try SQL and compare the weekly totals against your source file."})

    def register(self, email=LOGIN["email"]):
        data = {**LOGIN, "email": email, "first_name": "Alex", "last_name": "Demo"}
        self.assertEqual(self.client.post("/api/auth/register", json=data).status_code, 201)

    def test_guest_denied(self):
        self.assertEqual(self.client.get(PROFILE).status_code, 401)
        self.assertEqual(self.client.put(PROFILE, json=FIELDS).status_code, 401)

    def test_resume_and_return(self):
        self.register()
        self.assertIsNone(self.client.get(PROFILE).json()["plan"])
        self.client.put(PROFILE, json={"hobby": "Cricket"})
        self.client.post("/api/auth/logout")
        self.client.post("/api/auth/login", json=LOGIN)
        self.assertEqual(self.client.get(PROFILE).json()["answers"]["hobby"], "Cricket")
        self.assertIsNone(self.client.get(PROFILE).json()["plan"])
        answer = self.client.put(PROFILE, json=FIELDS).json()
        self.assertEqual(answer["plan"]["module"], "SQL")
        self.client.post("/api/auth/logout")
        self.client.post("/api/auth/login", json=LOGIN)
        self.assertEqual(self.client.get(PROFILE).json(), answer)
        self.ai.assert_called_once()

    def test_profile_isolation_and_validation(self):
        self.register()
        self.assertEqual(self.client.put(PROFILE, json={**FIELDS, "area": "Unknown"}).status_code, 422)
        self.assertEqual(self.client.put(PROFILE, json={**FIELDS, "user_id": 2}).status_code, 422)
        self.assertEqual(self.client.put(PROFILE, json={"finish": True}).status_code, 422)
        self.client.put(PROFILE, json=FIELDS)
        self.client.post("/api/auth/logout")
        self.register("second@example.org")
        self.assertEqual(self.client.get(PROFILE).json()["answers"], {})

    def test_cached_insights_and_privacy(self):
        self.register()
        for _ in range(2):
            result = self.client.put(PROFILE, json=FIELDS).json()
            self.assertEqual(result["plan"]["source"], "gemini")
        self.ai.assert_called_once()
        for value in LOGIN.values():
            self.assertNotIn(value, self.ai.call_args.args[0])

    def test_quota_fallback_and_retry(self):
        self.register()
        self.ai.side_effect = RuntimeError("Quota")
        data = FIELDS
        self.assertEqual(self.client.put(PROFILE, json=data).json()["plan"]["source"], "interim")
        self.ai.side_effect = None
        result = self.client.put(PROFILE, json={**data, "retry": True}).json()
        self.assertEqual(result["plan"]["source"], "gemini")

    def test_personalised_chat_and_logout(self):
        self.register()
        self.client.put(PROFILE, json=FIELDS)
        base = "backend.services.chatbot_service."
        with patch(base + "detect_intent", return_value={}), patch(
            base + "generate_response", return_value="OK"
        ) as model:
            self.client.post("/api/chat", json={"message": "Help me choose"})
            prompt = model.call_args.args[0]
            self.assertIn("Cricket", prompt)
            self.assertNotIn(LOGIN["email"], prompt)
            self.client.post("/api/auth/logout")
            self.client.post("/api/chat", json={"message": "Help me choose"})
            self.assertEqual(model.call_args.args[0], "Help me choose")

    def test_senior_goal_preserved(self):
        self.register()
        data = {**FIELDS, "hobby": "Going to gym, and sports.",
                "strength": "problem solving", "skills": "Python and SQL",
                "goal": "I want to grow into a Senior Data Engineer."}
        self.client.put(PROFILE, json={"hobby": data["hobby"]})
        self.ai.assert_not_called()
        self.ai.return_value = self.ai.return_value.replace('"module": "SQL"', '"module": "ETL"')
        plan = self.client.put(PROFILE, json=data).json()["plan"]
        self.assertEqual(plan["role"], "Senior Data Engineer")
        self.assertEqual(plan["module"], "ETL")
        self.assertEqual(plan["source"], "gemini")

    def test_legacy_local_cards_survive_login(self):
        self.register()
        answers = {**FIELDS, "strength": "problem solving", "hobby": "Gym and sports",
                   "goal": "I want to be a Senior Data engineer."}
        answers.pop("finish")
        with database.connect() as db:
            db.execute("INSERT INTO learner_profiles VALUES (1,?,?,0)",
                       (json.dumps(answers), json.dumps({"source": "local"})))
        saved = self.client.get(PROFILE).json()
        self.assertFalse(saved["use_ai"])
        self.assertIn("training", saved["plan"]["strengths"])
        self.assertIn("design review", saved["plan"]["guidance"])
        self.assertEqual(saved["plan"]["role"], "Senior Data Engineer")
        with database.connect() as db:
            raw = db.execute("SELECT plan FROM learner_profiles").fetchone()[0]
            self.assertEqual(json.loads(raw), saved["plan"])
        self.client.post("/api/auth/logout")
        self.client.post("/api/auth/login", json=LOGIN)
        self.assertEqual(self.client.get(PROFILE).json(), saved)
        self.ai.assert_not_called()

    def test_only_changed_answers_rebuild_cards(self):
        self.register()
        first = self.client.put(PROFILE, json=FIELDS).json()
        self.assertEqual(self.client.put(PROFILE, json=FIELDS).json(), first)
        self.ai.return_value = self.ai.return_value.replace("Teamwork", "Creative thinking")
        edited = self.client.put(PROFILE, json={**FIELDS, "strength": "Creativity"}).json()
        self.assertNotEqual(first["plan"], edited["plan"])
        self.assertEqual(self.client.get(PROFILE).json(), edited)
        self.assertEqual(self.ai.call_count, 2)

    def test_unavailable_module_gets_interim_plan(self):
        self.register()
        self.ai.return_value = self.ai.return_value.replace('"module": "SQL"', '"module": "X"')
        plan = self.client.put(PROFILE, json=FIELDS).json()["plan"]
        self.assertEqual(plan["source"], "interim")
        self.assertEqual(plan["module"], "SQL")
