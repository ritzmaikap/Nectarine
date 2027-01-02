"""Exercise the actual HTTP contract without making Google API calls."""
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app


def test_guest_chat_isolation():
    """Verify per-browser history, follow-up context and ID rotation."""
    base = "backend.services.chatbot_service."
    with (
        TestClient(app) as first,
        TestClient(app) as second,
        patch(base + "detect_intent", return_value={}) as detect,
        patch(base + "generate_response", return_value="A sample answer.") as generate,
    ):
        assert first.get("/app/").status_code == 200
        history = "/api/chat/history"
        response = first.get(history)
        assert response.json() == {"turns": []}
        assert "httponly" in response.headers["set-cookie"].lower()
        assert first.post("/api/chat", json={"message": "Explain JOIN"}).status_code == 200
        original = detect.call_args.kwargs["session_id"]
        first.post("/api/chat", json={"message": "Give an example"})
        assert detect.call_args.kwargs["session_id"] == original
        assert "Explain JOIN" in generate.call_args.args[0]
        assert len(first.get(history).json()["turns"]) == 2
        assert second.get(history).json()["turns"] == []
        second.post("/api/chat", json={"message": "Hello"})
        assert detect.call_args.kwargs["session_id"] != original
        assert generate.call_args.args[0] == "Hello"
        assert first.delete(history).status_code == 200
        assert first.get(history).json()["turns"] == []
        first.post("/api/chat", json={"message": "Fresh start"})
        assert detect.call_args.kwargs["session_id"] != original
        assert generate.call_args.args[0] == "Fresh start"
        assert len(second.get(history).json()["turns"]) == 1


def test_memory_limit_and_errors():
    """Reject unexpected origins and keep only successful, recent turns."""
    base = "backend.services.chatbot_service."
    with (
        TestClient(app) as client,
        patch(base + "detect_intent", return_value={}),
        patch(base + "generate_response", return_value="OK") as model,
    ):
        for number in range(8):
            assert client.post("/api/chat", json={"message": str(number)}).status_code == 200
        model.side_effect = RuntimeError("Provider offline")
        assert client.post("/api/chat", json={"message": "Retry"}).status_code == 503
        assert client.delete("/api/chat/history", headers={"Origin": "https://other.example"}).status_code == 403
        turns = client.get("/api/chat/history").json()["turns"]
        assert len(turns) == 6 and turns[0] == ["2", "OK"]
