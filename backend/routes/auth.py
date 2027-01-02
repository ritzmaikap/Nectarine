"""JSON account endpoints. No login data is sent to the AI providers."""
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from fastapi.responses import JSONResponse

from backend.core.database import connect
from backend.core.security import (
    AUTH_COOKIE, current_user, hash_password, revoke, sign_in, verify_password,
)
from backend.schemas.user import Login, Registration
from backend.services.chat_memory import check_origin, discard_chat


class PrivateRoute(APIRoute):
    """Avoid FastAPI's default echo of invalid input in authentication errors."""
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def run(request):
            try:
                result = await handler(request)
            except RequestValidationError:
                result = JSONResponse({"detail": "Check your email, name and password length."}, 422)
            result.headers["Cache-Control"] = "no-store"
            return result

        return run


router = APIRouter(prefix="/api/auth", tags=["Accounts"], route_class=PrivateRoute,
                   dependencies=[Depends(check_origin)])
# Keep failed logins on the same password verification path for unknown addresses.
DUMMY_HASH = hash_password("unused comparison value")


@router.post("/register", status_code=201)
def register(payload: Registration, request: Request, response: Response):
    """Create an account and its first session in the same transaction."""
    public = payload.model_dump(exclude={"password"})
    encoded = hash_password(payload.password.get_secret_value())
    with connect() as db:
        try:
            cursor = db.execute("""
                INSERT INTO users(first_name,last_name,preferred_name,email,password_hash)
                VALUES(:first_name,:last_name,:preferred_name,:email,:password_hash)
            """, {**public, "password_hash": encoded})
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Email already registered. Try signing in.") from None
        sign_in(db, cursor.lastrowid, request, response)
    discard_chat(request, response)
    return {"user": public}


@router.post("/login")
def login(payload: Login, request: Request, response: Response):
    with connect() as db:
        row = db.execute("SELECT * FROM users WHERE email=?", (payload.email,)).fetchone()
        valid = verify_password(payload.password.get_secret_value(),
                                row["password_hash"] if row else DUMMY_HASH)
        if not valid or not row:
            raise HTTPException(401, "Incorrect email or password.")
        sign_in(db, row["id"], request, response)
    discard_chat(request, response)
    return {"user": {k: row[k] for k in ("first_name", "last_name", "preferred_name", "email")}}


@router.get("/me")
def me(request: Request):
    """A missing or expired session returns the guest state."""
    return {"user": current_user(request)}


@router.post("/logout")
def logout(request: Request, response: Response):
    with connect() as db:
        revoke(db, request)
    response.delete_cookie(AUTH_COOKIE, path="/api", httponly=True, samesite="strict")
    discard_chat(request, response)
    return {"user": None}
