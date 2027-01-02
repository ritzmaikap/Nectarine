"""Argon2id password hashing and server-side session lifecycle."""
import hashlib
import secrets
import time

from cryptography.exceptions import InvalidKey
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from fastapi import Request, Response

from backend.core.database import connect

AUTH_COOKIE = "nectarine_auth"
LIFETIME = 8 * 60 * 60


def hash_password(password: str) -> str:
    # The encoded string contains the salt and parameters used for verification.
    return Argon2id(
        salt=secrets.token_bytes(16), length=32, iterations=3,
        lanes=1, memory_cost=32768,
    ).derive_phc_encoded(password.encode())


def verify_password(password: str, encoded: str) -> bool:
    try:
        Argon2id.verify_phc_encoded(password.encode(), encoded)
        return True
    except InvalidKey:
        return False


def token_digest(request: Request) -> str:
    # Session IDs have high entropy. Only the digest is stored in SQLite.
    return hashlib.sha256(request.cookies.get(AUTH_COOKIE, "").encode()).hexdigest()


def revoke(db, request: Request) -> None:
    db.execute("DELETE FROM sessions WHERE token_hash=? OR expires_at<=?",
               (token_digest(request), int(time.time())))


def sign_in(db, user_id: int, request: Request, response: Response) -> None:
    """Replace any prior sign-in on this browser, including account changes."""
    revoke(db, request)
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)",
               (hashlib.sha256(token.encode()).hexdigest(), user_id, int(time.time()) + LIFETIME))
    response.set_cookie(AUTH_COOKIE, token, path="/api", httponly=True,
                        secure=request.url.scheme == "https", samesite="strict",
                        max_age=LIFETIME)


def current_user(request: Request) -> dict | None:
    if not request.cookies.get(AUTH_COOKIE):
        return None
    with connect() as db:
        row = db.execute("""
            SELECT u.first_name, u.last_name, u.preferred_name, u.email
            FROM users u JOIN sessions s ON s.user_id=u.id
            WHERE s.token_hash=? AND s.expires_at>?
        """, (token_digest(request), int(time.time()))).fetchone()
    return dict(row) if row else None


def chat_owner(request: Request) -> str:
    """Bind private chats to one valid sign-in, even if a chat cookie is replayed."""
    return token_digest(request) if current_user(request) else "guest"
