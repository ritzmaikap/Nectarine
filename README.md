# Nectarine

Nectarine is a personalised educational platform designed to help
learners identify their strengths, explore technical career paths
and develop relevant industry skills.

The platform is being developed with a conversational learning
assistant named Eureka, combining intent recognition, large language
models and personalised learning recommendations.

## Development Status

Current version: v0.1.0

Next milestone: v0.2.0 — Gemini LLM Integration

## Implemented Features

- FastAPI backend application
- REST API endpoints
- Application health monitoring
- Interactive Swagger UI documentation
- Automated API endpoint testing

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
| Conversational AI | Google Dialogflow | Planned |
| Generative AI | Google Gemini | Planned |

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

## Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Retrieve application metadata |
| GET | `/api/health` | Check application health |

## Running Tests

```bash
python -m pytest -v
```

## Versioning

Nectarine follows Semantic Versioning.

Release history is maintained in [CHANGELOG.md](CHANGELOG.md).

