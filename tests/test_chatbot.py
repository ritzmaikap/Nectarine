"""
Automated tests for the Eureka chatbot API.

Uses mocked Gemini responses to validate request handling,
response formatting and error handling without consuming
external API quota.
"""

from unittest.mock import patch

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from backend.main import app


# Create a test client for the FastAPI application.
client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_client_session():
    """
    Isolate chatbot sessions between independent tests.

    Clear cookies before and after each test to prevent
    conversation history from affecting subsequent tests.
    """

    client.cookies.clear()

    yield

    client.cookies.clear()

# Mock the Gemini function where the chatbot service imports it.
GEMINI_MOCK_PATH = "backend.services.chatbot_service.generate_response"

DIALOGFLOW_MOCK_PATH = (
    "backend.services.chatbot_service.detect_intent"
)


@pytest.fixture(autouse=True)
def mock_dialogflow():
    """
    Mock Dialogflow by default to prevent external API calls
    during automated chatbot endpoint testing.
    """

    with patch(DIALOGFLOW_MOCK_PATH, return_value={}) as mock:
        yield mock

def test_chatbot_success() -> None:
    """Verify successful chatbot response generation."""

    mock_response = "SQL stands for Structured Query Language."

    with patch(GEMINI_MOCK_PATH, return_value=mock_response) as mock_gemini:

        response = client.post(
            "/api/chat",
            json={"message": "What is SQL?"},
        )

        assert response.status_code == status.HTTP_200_OK

        assert response.json() == {
            "response": mock_response,
            "chatbot": "Eureka",
        }

        # Ensure the message reaches the AI service exactly once.
        mock_gemini.assert_called_once_with("What is SQL?")


@pytest.mark.parametrize(
    "payload",
    [
        {"message": ""},
        {"message": "     "},
        {"message": "A" * 2001},
        {},
        {"message": 123},
        {"message": "Hello", "unexpected": "value"},
    ],
)
def test_invalid_chatbot_requests(payload: dict) -> None:
    """Reject invalid messages before contacting Gemini."""

    with patch(GEMINI_MOCK_PATH) as mock_gemini:

        response = client.post("/api/chat", json=payload)

        assert response.status_code == 422

        # Invalid input must not consume external API quota.
        mock_gemini.assert_not_called()


def test_chatbot_service_failure() -> None:
    """Verify graceful handling of an unavailable AI service."""

    with patch(
        GEMINI_MOCK_PATH,
        side_effect=RuntimeError("Simulated Gemini failure"),
    ):

        response = client.post(
            "/api/chat",
            json={"message": "Explain machine learning."},
        )

        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE

        assert response.json() == {
            "detail": (
                "Eureka is temporarily unavailable. "
                "Please try again later."
            )
        }


def test_message_whitespace_removal() -> None:
    """Verify that surrounding whitespace is removed."""

    with patch(
        GEMINI_MOCK_PATH,
        return_value="Hello!",
    ) as mock_gemini:

        response = client.post(
            "/api/chat",
            json={"message": "   Hello   "},
        )

        assert response.status_code == status.HTTP_200_OK

        mock_gemini.assert_called_once_with("Hello")