"""
API routes for the Eureka conversational assistant.

Handles incoming chatbot requests, response formatting
and application-level error handling.
"""

from fastapi import APIRouter, HTTPException, Request, Response

from backend.services.chat_memory import check_origin, get_chat

from backend.schemas.chatbot import ChatRequest, ChatResponse
from backend.routes.profile import learner_context
from backend.services.chatbot_service import process_message


# Group conversational endpoints under the API namespace.
router = APIRouter(
    prefix="/api",
    tags=["Chatbot"],
)


@router.get("/chat/history", summary="Restore the current guest conversation")
def read_history(request: Request, response: Response) -> dict:
    """Restore up to six recent turns after a refresh."""
    check_origin(request)
    session = get_chat(request, response)
    with session.lock:
        return {"turns": list(session.turns)}


@router.delete("/chat/history", summary="Start a new conversation")
def reset_history(request: Request, response: Response) -> dict:
    """Discard server history and rotate both guest and Dialogflow IDs."""
    check_origin(request)
    get_chat(request, response, reset=True)
    return {"turns": []}


@router.post("/chat", response_model=ChatResponse, summary="Send a message to Eureka")
def chat(payload: ChatRequest, request: Request, response: Response) -> ChatResponse:
    """Keep the v0.3 response contract and serialise turns within one session."""
    check_origin(request)
    session = get_chat(request, response)
    with session.lock:
        try:
            # Refresh approved fields for every question, including after profile changes.
            session.learner = learner_context(request) if session.owner != "guest" else None
            reply = process_message(payload.message, session=session)
            result = ChatResponse(response=reply)
        except RuntimeError as exc:
            # Preserve the existing API error response contract.
            raise HTTPException(
                status_code=503,
                detail=(
                    "Eureka is temporarily unavailable. "
                    "Please try again later."
                ),
            ) from exc
        session.turns.append((payload.message, reply))
        return result
