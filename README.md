# Nectarine

Nectarine is a personalised educational platform designed to help
learners identify their strengths, explore technical career paths
and develop relevant industry skills.

The platform is being developed with a conversational learning
assistant named Eureka, combining intent recognition, large language
models and personalised learning recommendations.

## Development Status

Current version: v0.6.0

## Implemented Features

- FastAPI backend application
- REST API endpoints
- Application health monitoring
- Interactive Swagger UI documentation
- Automated API endpoint testing
- Gemini-powered conversational AI assistant (Eureka).
- Chatbot REST API with input validation and error handling.
- Mock-based automated API testing.
- Google Dialogflow ES integration.
- Hybrid intent-based and generative AI response routing.
- Confidence-based intent validation.
- Automated Dialogflow intent configuration.
- Gemini fallback for general and technical enquiries.
- Responsive educational dashboard.
- Interactive Eureka chatbot with animated transitions.
- Frontend integration with FastAPI REST endpoints.
- Session-based conversational memory.
- Guest conversation isolation using HTTP-only cookies.
- Chat history restoration and conversation reset.
- Context-aware, concise educational responses.
### Personalised Learner Onboarding

- Conversational onboarding powered by Eureka.
- Collection of learner interests, strengths, technical skills and career goals.
- Gemini-powered analysis of individual strengths and transferable skills.
- Personalised career recommendations with suggested learning pathways.
- Persistent learner insights across authenticated sessions.
- Profile editing with automatic regeneration of personalised guidance.
- Context-aware chatbot responses based on learner profiles.
- Local guidance fallback when AI services are unavailable.

## Planned Features

- Google Dialogflow integration
- Google Gemini LLM integration
- Internet-grounded conversational responses
- Session-based conversation management
- Secure user authentication
- Conversational user onboarding
- Personalised career recommendations
- Learning modules and progress tracking
- Career counselling integration

## Technology Stack

| Component | Technology | Status |
|---|---|---|
| Programming Language | Python 3.12 | Implemented |
| Backend | FastAPI | Implemented |
| Application Server | Uvicorn | Implemented |
| Testing | Pytest | Implemented |
| Frontend | HTML, CSS, JavaScript | Planned |
| Database | SQLite | Planned |
| ORM | SQLAlchemy | Planned |
| Conversational AI | Google Dialogflow | Implemented |
| Generative AI | Google Gemini | Implemented |

## Project Structure

```text
Nectarine/
├── backend/
│   ├── core/
│   ├── models/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── frontend/
│   ├── css/
│   ├── js/
│   └── index.html
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── CHANGELOG.md
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Conda

### Clone the repository

```bash
git clone https://github.com/ritzmaikap/Nectarine.git
cd Nectarine
```

### Create and activate the development environment

```bash
conda create -n nectarine python=3.12 pip
conda activate nectarine
```

### Install dependencies

```bash
python -m pip install -r requirements-dev.txt
```

### Environment Configuration

Create a local environment configuration file if one does not already exist.

```bash
cp -n .env.example .env
```

Configure the following environment variables:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

Obtain an API key from Google AI Studio.

Keep API credentials private and exclude `.env` from version control.

### Start the application

```bash
python -m uvicorn backend.main:app --reload
```

## API Documentation

| Service | URL |
|---|---|
| Application | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| GET | `/app/` | Access the Nectarine dashboard |
| GET | `/api/chat/history` | Retrieve recent conversation history |
| DELETE | `/api/chat/history` | Reset the current conversation |

## Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Retrieve application metadata |
| GET | `/api/health` | Check application health |
| POST | `/api/chat` | Generate a conversational response using Eureka |
| POST | /api/auth/register | Register a new user |
| POST | /api/auth/login | Authenticate a user |
| GET | /api/auth/me | Retrieve authenticated user details |
| POST | /api/auth/logout | Invalidate the current session |

## Running Tests

```bash
python -m pytest -v
```

## Versioning

Nectarine follows Semantic Versioning.

Release history is maintained in [CHANGELOG.md](CHANGELOG.md).

