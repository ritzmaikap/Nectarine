"""
API routes for the Eureka conversational assistant.

Handles incoming chatbot requests, response formatting
and application-level error handling.
"""

from fastapi import APIRouter, HTTPException, status

from backend.schemas.chatbot import ChatRequest, ChatResponse
from backend.services.chatbot_service import process_message


# Group conversational endpoints under the API namespace.
router = APIRouter(
    prefix="/api",
    tags=["Chatbot"],
)


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a message to Eureka",
    responses={
        503: {
            "description": "AI service temporarily unavailable."
        },
    },
)
def chat(request: ChatRequest) -> ChatResponse:
    """
    Send a user message to Eureka and return its response.

    The request is validated before being forwarded
    to the chatbot orchestration service.
    """

    try:
        response = process_message(request.message)

        return ChatResponse(response=response)

    except RuntimeError as exc:
        # Avoid exposing internal service details to API clients.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Eureka is temporarily unavailable. Please try again later.",
        ) from exc