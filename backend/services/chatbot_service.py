"""
Chatbot orchestration service for Eureka.

Routes platform-specific enquiries to Dialogflow and
generative questions to Google Gemini.
"""

import logging

from backend.services.chat_memory import Conversation

from backend.services.dialogflow_service import detect_intent
from backend.services.gemini_service import generate_response

# Use Uvicorn's configured logger to display routing decisions.
logger = logging.getLogger("uvicorn.error")

# Only approved intents may return predefined responses.
PLATFORM_INTENTS = {
    "platform.about",
    "platform.navigation",
    "platform.registration",
    "platform.modules",
    "platform.progress",
    "platform.counsellor",
    "chatbot.identity",
    "Default Welcome Intent",
}

# Initial threshold for accepting a Dialogflow classification.
# This can be adjusted after reviewing real conversations.
CONFIDENCE_THRESHOLD = 0.70


def process_message(message: str, session: Conversation | None = None) -> str:
    """
    Select the appropriate response provider for a user message.

    Platform enquiries with sufficiently confident intent
    matches use predefined responses. Other questions
    are delegated to Gemini.
    """

    # Only the current message goes through intent classification.
    result = (detect_intent(message, session_id=session.dialogflow_id)
              if session else detect_intent(message))

    intent = result.get("intent", "")
    response = result.get("response", "")
    confidence = result.get("confidence", 0.0)
    is_fallback = result.get("is_fallback", False)

    # Use Dialogflow for recognised platform enquiries.
    if (
        intent in PLATFORM_INTENTS
        and confidence >= CONFIDENCE_THRESHOLD
        and not is_fallback
        and response.strip()
    ):
        logger.info(
            "Provider: Dialogflow | Intent: %s | Confidence: %.2f",
            intent,
            confidence,
        )

        return response.strip()

    # Career guidance, general knowledge, uncertain matches
    # and unavailable Dialogflow requests fall back to Gemini.
    logger.info(
        "Provider: Gemini | Detected intent: %s",
        intent or "Unclassified",
    )

    return generate_response(session.prompt(message) if session else message)