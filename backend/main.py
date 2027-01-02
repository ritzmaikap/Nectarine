"""
Nectarine API - Application Entry Point.

Initialises the FastAPI application and provides endpoints
for application information and service health monitoring.
"""

from pathlib import Path

from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, status
from backend.routes.profile import router as profile_router
from backend.routes.auth import router as auth_router
from backend.routes.chatbot import router as chatbot_router
import logging

# Log application events for local development and debugging.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

# Application metadata displayed in the OpenAPI documentation.
app = FastAPI(
    title="Nectarine API",
    description=(
        "Backend services for the Nectarine learning platform, "
        "including conversational AI, personalised learning "
        "and career guidance."
    ),
    version="0.6.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Register Eureka's conversational API endpoints.
app.include_router(chatbot_router)
app.include_router(auth_router)
app.include_router(profile_router)

# Limit static serving to frontend files. Never expose the repository root.
FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
app.mount("/app", StaticFiles(directory=FRONTEND, html=True), name="frontend")

@app.get(
    "/",
    tags=["General"],
    summary="Get application information",
    status_code=status.HTTP_200_OK,
)
def root() -> dict[str, str]:
    """
    Return basic information about the Nectarine API.

    Returns:
        A dictionary containing the application name,
        current version and operational status.
    """

    return {
        "application": app.title,
        "version": app.version,
        "status": "running",
    }


@app.get(
    "/api/health",
    tags=["Health"],
    summary="Check application health",
    status_code=status.HTTP_200_OK,
)
def health_check() -> dict[str, str]:
    """
    Check whether the API is running and responding to requests.

    Returns:
        A dictionary containing the service health
        status and service name.
    """

    # This lightweight check excludes external dependencies
    # so it can independently verify API availability.
    return {
        "status": "healthy",
        "service": "Nectarine Backend",
    }