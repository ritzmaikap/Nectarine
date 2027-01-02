"""Persist onboarding separately from authentication. Only the cookie selects the user."""
import json
import time

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.core.database import connect
from backend.core.security import token_digest
from backend.services.chat_memory import check_origin, discard_chat
from backend.services.learner import TRACKS, VERSION, build_plan, interim_plan


router = APIRouter(prefix="/api/profile", tags=["Learner profile"],
                   dependencies=[Depends(check_origin)])


class ProfileInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    hobby: str = Field(default="", max_length=220)
    strength: str = Field(default="", max_length=220)
    area: str = Field(default="", max_length=60)
    skills: str = Field(default="", max_length=220)
    goal: str = Field(default="", max_length=220)
    finish: bool = False
    retry: bool = False

    @model_validator(mode="after")
    def validate_fields(self):
        if self.area and self.area not in TRACKS:
            raise ValueError("Choose a listed track.")
        if self.finish and not all(self.answers().values()):
            raise ValueError("Complete all five answers.")
        return self

    def answers(self):
        return self.model_dump(exclude={"finish", "retry"})


def identity(request: Request, db) -> int | None:
    row = db.execute("SELECT user_id FROM sessions WHERE token_hash=? AND expires_at>?",
                     (token_digest(request), int(time.time()))).fetchone()
    return row[0] if row else None


def load(db, user_id: int) -> dict:
    row = db.execute("SELECT * FROM learner_profiles WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        return {"answers": {}, "plan": None, "use_ai": False}
    answers, plan = json.loads(row["answers"]), json.loads(row["plan"])
    if plan and plan.get("version", 0) < VERSION:
        # Keep previously generated insights intact. Old local templates can
        # be upgraded without a model request or a change to sharing settings.
        if plan.get("source") == "gemini" and plan.get("strengths") and plan.get("guidance"):
            plan["version"] = VERSION
        else:
            plan = interim_plan(answers)
            plan["source"] = "local"
        # An edit from another tab takes precedence over this one-time upgrade.
        changed = db.execute(
            "UPDATE learner_profiles SET plan=? WHERE user_id=? AND plan=? AND answers=?",
            (json.dumps(plan), user_id, row["plan"], row["answers"]),
        )
        if not changed.rowcount:
            return load(db, user_id)
    return {"answers": answers, "plan": plan, "use_ai": bool(row["use_ai"])}


@router.get("")
def read_profile(request: Request, response: Response) -> dict:
    response.headers["Cache-Control"] = "no-store"
    with connect() as db:
        uid = identity(request, db)
        if not uid:
            raise HTTPException(401, "Please sign in again.")
        return load(db, uid)


@router.put("")
def save_profile(payload: ProfileInput, request: Request, response: Response) -> dict:
    """Cache finished plans. Keep a completed profile intact during editing."""
    response.headers["Cache-Control"] = "no-store"
    previous = read_profile(request, response)
    answers = payload.answers()
    if previous["plan"] and not payload.finish:
        raise HTTPException(409, "Profile completed in another tab. Please refresh.")
    if (previous["plan"] and previous["answers"] == answers
            and not (payload.retry and previous["plan"]["source"] == "interim")):
        return previous

    # Never hold a database transaction open while calling the model.
    plan = build_plan(answers) if payload.finish else None
    if (plan and plan["source"] == "interim" and previous["plan"]
            and previous["plan"]["source"] == "gemini" and previous["answers"] == answers):
        # A temporary outage must not replace an existing good plan.
        return previous
    with connect() as db:
        uid = identity(request, db)
        if not uid:
            raise HTTPException(401, "Please sign in again.")
        db.execute("""
            INSERT INTO learner_profiles(user_id, answers, plan, use_ai)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET answers=excluded.answers,
                plan=excluded.plan, use_ai=excluded.use_ai
        """, (uid, json.dumps(answers), json.dumps(plan), int(payload.finish)))
    if previous["plan"]:
        discard_chat(request, response)
    return {"answers": answers, "plan": plan, "use_ai": payload.finish}


def learner_context(request: Request) -> dict | None:
    """Only share approved learning fields. Never include identity or credentials."""
    with connect() as db:
        uid = identity(request, db)
        if not uid:
            return None
        state = load(db, uid)
    if not state["plan"] or not state["use_ai"]:
        return None
    return {**state["answers"], "suggested_role": state["plan"]["role"],
            "first_module": state["plan"]["module"]}
