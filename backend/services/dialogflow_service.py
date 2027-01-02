"""
Dialogflow ES integration service for Eureka.

Detects user intentions through the Dialogflow REST API
and retrieves configured fulfilment responses.
"""

import logging
from uuid import uuid4

import google.auth
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import AuthorizedSession
from requests.exceptions import RequestException

from backend.core.config import (
    DIALOGFLOW_LANGUAGE_CODE,
    DIALOGFLOW_PROJECT_ID,
    DIALOGFLOW_REGION,
)


logger = logging.getLogger(__name__)


def detect_intent(message: str) -> dict:
    """
    Detect the user's intent using Dialogflow ES.

    Args:
        message: Validated message submitted by the user.

    Returns:
        Intent name, fulfilment response, confidence score
        and fallback status.
    """

    # Route longer messages directly to Gemini because
    # Dialogflow ES limits text input to 256 characters.
    if len(message) > 256:
        return {}

    if not DIALOGFLOW_PROJECT_ID:
        logger.warning("Dialogflow project ID is missing.")
        return {}

    # Temporary per-request identifier.
    # Conversation-level sessions will be introduced in v0.4.0.
    session_id = str(uuid4())

    # Construct the appropriate regional API endpoint.
    if DIALOGFLOW_REGION == "global":
        hostname = "dialogflow.googleapis.com"
        location = ""
    else:
        hostname = (
            f"{DIALOGFLOW_REGION}-dialogflow.googleapis.com"
        )
        location = f"/locations/{DIALOGFLOW_REGION}"

    url = (
        f"https://{hostname}/v2/projects/"
        f"{DIALOGFLOW_PROJECT_ID}{location}"
        f"/agent/sessions/{session_id}:detectIntent"
    )

    # Prepare the text-based intent detection request.
    payload = {
        "queryInput": {
            "text": {
                "text": message,
                "languageCode": DIALOGFLOW_LANGUAGE_CODE,
            }
        }
    }

    try:
        # Authenticate using Google Application Default Credentials.
        credentials, _ = google.auth.default(
            scopes=[
                "https://www.googleapis.com/auth/cloud-platform"
            ],
            quota_project_id=DIALOGFLOW_PROJECT_ID,
        )

        with AuthorizedSession(credentials) as session:

            response = session.post(
                url,
                json=payload,
                timeout=10,
            )

            response.raise_for_status()

            result = response.json().get("queryResult", {})

            intent = result.get("intent", {})

            return {
                "intent": intent.get("displayName", ""),
                "response": result.get("fulfillmentText", ""),
                "confidence": result.get(
                    "intentDetectionConfidence", 0.0
                ),
                "is_fallback": intent.get("isFallback", False),
            }

    except (GoogleAuthError, RequestException, ValueError) as exc:
        # Keep Eureka available through Gemini if Dialogflow fails.
        logger.warning(
            "Dialogflow intent detection failed: %s",
            type(exc).__name__,
        )

        return {}