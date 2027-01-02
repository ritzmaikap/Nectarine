# Changelog

All notable changes to Nectarine are documented in this file.

This project follows Semantic Versioning.

## [Unreleased]

## [0.6.0] - Personalised Learner Onboarding and AI Career Guidance

### Added

- Conversational onboarding experience for newly registered learners.
- Persistent learner profiles using SQLite.
- Gemini-powered strengths analysis and career recommendations.
- Personalised dashboard with saved learner insights.
- Profile management API endpoints.
- Profile-aware conversational context for Eureka.
- Automated tests for profile management and insight persistence.

### Changed

- Authentication flow to support personalised onboarding.
- Dashboard rendering for new and returning learners.
- Chat session management to incorporate learner context.

### Fixed

- Personalised insights disappearing after subsequent logins.
- Unnecessary regeneration of unchanged learner insights.
- Generic dashboard messages replacing saved career guidance.

## [0.5.0] - 2027-01-02

### Added

- SQLite database integration for persistent user storage.
- User registration and login through interactive modals.
- Argon2id password hashing.
- Database-backed authentication sessions with eight-hour expiry.
- HTTP-only session cookies.
- Duplicate email validation.
- Personalised greetings using preferred names.
- Server-side logout and session invalidation.
- Conversation isolation between guests and authenticated users.
- Automated authentication and session lifecycle tests.

## [0.4.0] - 2027-01-02

### Added

- Responsive frontend using HTML, CSS and JavaScript.
- Interactive Eureka chatbot with animated minimisation.
- Integration between the frontend and FastAPI backend.
- Session-based conversation memory.
- Conversation history retrieval and reset endpoints.
- Automated session isolation and history tests.

### Changed

- Refined Eureka's conversational personality.
- Improved response length and educational explanations.
- Introduced conversation-aware Gemini responses.
- Improved automated test isolation.

### Limitations

- Conversation history is stored in server memory.
- Sessions expire after 30 minutes of inactivity.
- Chat history resets when the backend restarts.

## [0.3.0] - 2027-01-02

### Added

- Google Dialogflow ES integration with authenticated API requests.
- Eight custom conversational intents and 48 training phrases.
- Automated intent configuration script.
- Confidence-based chatbot response routing.
- Gemini fallback for unrecognised and low-confidence intents.
- Provider selection logging.
- Automated hybrid routing and regression tests.

## [0.2.0] - 2026-12-30

### Added

- Google Gemini LLM integration using the Google Gen AI SDK.
- Eureka conversational assistant with customised system instructions.
- Centralised environment-based configuration.
- Chatbot orchestration service.
- POST /api/chat endpoint.
- Pydantic request and response validation.
- Error handling for unavailable AI services.
- Mock-based automated chatbot API tests.

## [0.1.0] - 2026-12-29

### Added

- Initial frontend and backend project structure.
- FastAPI application with application metadata.
- Root endpoint for retrieving application information.
- Health check endpoint for monitoring API availability.
- Interactive API documentation using Swagger UI and ReDoc.
- Automated endpoint tests using pytest and TestClient.
- Separate application and development dependencies.
- Environment configuration template.
- Git ignore rules for credentials, databases and local files.
- Project installation and development documentation.