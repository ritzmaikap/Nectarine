"""Add missing Eureka intents to Dialogflow ES. Run from the Nectarine root."""

import argparse
import os
import re
from pathlib import Path

# Intent name -> response and sample utterances. FastAPI will send
# career.guidance and fallback requests to Gemini in the routing step.
INTENTS = {
    "platform.about": (
        "Nectarine helps you explore technical careers and practise skills through short exercises. Try Modules or Career guidance.",
        [
            "What is Nectarine?", "Tell me about Nectarine",
            "What does this platform do?", "Who is Nectarine for?",
            "What can I learn on this website?", "How does Nectarine help learners?",
        ],
    ),
    "platform.navigation": (
        "Start with Overview. Open Modules to practise, or Career guidance to compare roles. You can explore as a guest.",
        [
            "How do I use Nectarine?", "Show me around the website",
            "Where should I start on this site?", "Explain the navigation tabs",
            "How do I get around the dashboard?", "Give me a tour of Nectarine",
        ],
    ),
    "platform.registration": (
        "Choose Join free to create a profile. Already registered? Choose Sign in and use your email and password. Never send your password in chat.",
        [
            "How do I register?", "How can I sign up?",
            "Where do I create an account?", "How do I join Nectarine?",
            "Where do I sign in?", "How can I log in to my account?",
        ],
    ),
    "platform.modules": (
        "Open Modules and select a topic to reveal its exercise. You can try the exercises as a guest.",
        [
            "Where are the modules?", "Show me the course catalogue",
            "Where can I find learning modules?", "How do I open a lesson?",
            "How do I access the exercises?", "Where are the practice tasks?",
        ],
    ),
    "platform.progress": (
        "My journey will show your learning progress. Tracking is coming soon. For now, save completed exercises on your device.",
        [
            "Can I track my progress?", "How many lessons have I completed?",
            "Where is my progress tracker?", "What is My journey?",
            "Where can I see completed modules?", "Does Nectarine save my progress?",
        ],
    ),
    "platform.counsellor": (
        "Live career counselling is coming soon. I can help you compare roles and choose a practice exercise in the meantime.",
        [
            "Who is available for live career guidance?", "Can I book a mentor?",
            "Can I speak to a career counsellor?", "Is a career counselor online?",
            "Can I chat with a human adviser?", "How do I schedule a mentoring session?",
        ],
    ),
    "career.guidance": (
        "What skills do you already have, and what kind of work would you like to try?",
        [
            "How do I become a data engineer?", "Which career suits me?",
            "What should I learn after Python?", "What module should I do next?",
            "Help me choose a technical career", "How can I start a career in cloud engineering?",
        ],
    ),
    "chatbot.identity": (
        "I’m Eureka, Nectarine’s learning assistant. Ask me about the platform, technical concepts or your next learning step.",
        [
            "Who are you?", "What is your name?", "Are you a chatbot?",
            "What can you help me with?", "Who is Eureka?", "Introduce yourself",
        ],
    ),
}


def payload(name, response, phrases):
    """Format the training examples and text response for the v2 API."""
    return {
        "displayName": name,
        "trainingPhrases": [
            {"type": "EXAMPLE", "parts": [{"text": text}]} for text in phrases
        ],
        "messages": [{"text": {"text": [response]}}],
    }


def sync(request, agent_url):
    """Check the target agent first. Never replace existing or default intents."""
    agent = request("GET", agent_url)
    if agent.get("displayName", "").casefold() != "eureka":
        raise SystemExit("Expected an agent named Eureka. Check the project and region.")
    if not agent.get("defaultLanguageCode", "").startswith("en"):
        raise SystemExit("This setup expects an English agent.")

    url = agent_url + "/intents"
    existing = set()
    params = {}
    while True:
        page = request("GET", url, params=params)
        existing.update(item["displayName"] for item in page.get("intents", []))
        if not page.get("nextPageToken"):
            break
        params = {"pageToken": page["nextPageToken"]}

    for name, (answer, examples) in INTENTS.items():
        if name in existing:
            print("Kept existing:", name)
            continue
        request("POST", url, json=payload(name, answer, examples))
        print("Created:", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="List intents offline")
    args = parser.parse_args()
    if args.preview:
        for name, (answer, examples) in INTENTS.items():
            print(name, len(examples), "examples\n", answer)
        return

    import google.auth
    from dotenv import load_dotenv
    from google.auth.transport.requests import AuthorizedSession

    load_dotenv(Path.cwd() / ".env")
    project = os.getenv("DIALOGFLOW_PROJECT_ID", "").strip()
    region = os.getenv("DIALOGFLOW_REGION", "global").strip()
    if not all(re.fullmatch(r"[a-z0-9-]+", item) for item in (project, region)):
        raise SystemExit("Check DIALOGFLOW_PROJECT_ID and DIALOGFLOW_REGION in .env.")

    # Local Application Default Credentials keep tokens out of source control.
    credentials, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"],
        quota_project_id=project,
    )
    prefix = "" if region == "global" else region + "-"
    location = "" if region == "global" else "/locations/" + region
    url = f"https://{prefix}dialogflow.googleapis.com/v2/projects/{project}{location}/agent"
    print("Target:", project, region)
    with AuthorizedSession(credentials) as session:
        def request(method, endpoint, **kwargs):
            result = session.request(method, endpoint, timeout=30, **kwargs)
            if not result.ok:
                message = result.json().get("error", {}).get("message", result.reason)
                raise SystemExit(f"Dialogflow {result.status_code}: {message}")
            return result.json()

        sync(request, url)


if __name__ == "__main__":
    main()
