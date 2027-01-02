"""
Unit tests for Eureka's hybrid chatbot routing system.

Validates provider selection without making external
Dialogflow or Gemini API requests.
"""

from unittest.mock import patch

import pytest

from backend.services.chatbot_service import process_message


DIALOGFLOW_PATH = "backend.services.chatbot_service.detect_intent"
GEMINI_PATH = "backend.services.chatbot_service.generate_response"


def test_high_confidence_platform_intent() -> None:
    """Use Dialogflow for recognised platform enquiries."""

    intent = {
        "intent": "platform.about",
        "response": "Nectarine is a learning platform.",
        "confidence": 1.0,
        "is_fallback": False,
    }

    with (
        patch(DIALOGFLOW_PATH, return_value=intent),
        patch(GEMINI_PATH) as mock_gemini,
    ):
        result = process_message("What is Nectarine?")

        assert result == intent["response"]
        mock_gemini.assert_not_called()


def test_low_confidence_sql_misclassification() -> None:
    """
    Prevent SQL JOIN questions from being incorrectly
    answered as registration enquiries.
    """

    # Reproduce the misclassification observed during live testing.
    intent = {
        "intent": "platform.registration",
        "response": "Create an account.",
        "confidence": 0.59258497,
        "is_fallback": False,
    }

    message = "Explain SQL joins with examples"

    with (
        patch(DIALOGFLOW_PATH, return_value=intent),
        patch(GEMINI_PATH, return_value="SQL JOIN combines rows.")
        as mock_gemini,
    ):
        result = process_message(message)

        assert result == "SQL JOIN combines rows."
        mock_gemini.assert_called_once_with(message)


@pytest.mark.parametrize(
    "intent",
    [
        # Dialogflow service unavailable.
        {},

        # Default fallback intent.
        {
            "intent": "Default Fallback Intent",
            "confidence": 1.0,
            "is_fallback": True,
            "response": "Please repeat.",
        },

        # Career guidance requires generative responses.
        {
            "intent": "career.guidance",
            "confidence": 0.98,
            "is_fallback": False,
            "response": "Explore career paths.",
        },

        # Empty fulfilment response.
        {
            "intent": "platform.about",
            "confidence": 0.99,
            "is_fallback": False,
            "response": "",
        },
    ],
)
def test_gemini_fallback(intent: dict) -> None:
    """Verify that Gemini handles unsupported routing scenarios."""

    message = "Can you help me?"

    with (
        patch(DIALOGFLOW_PATH, return_value=intent),
        patch(GEMINI_PATH, return_value="Generated response")
        as mock_gemini,
    ):
        result = process_message(message)

        assert result == "Generated response"
        mock_gemini.assert_called_once_with(message)