
import secrets
import hashlib
import time

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database import get_db, fetch_one, execute


SESSION_DURATION = 86400

bearer_scheme = HTTPBearer(auto_error=False)


def hash_token(token: str):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


async def create_session(db, user_id: int):

    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)

    now = int(time.time())

    await execute(
        db,
        """
        INSERT INTO auth_sessions
        (user_id, token_hash, created_at, expires_at)
        VALUES (?, ?, ?, ?)
        """,
        user_id,
        token_hash,
        now,
        now + SESSION_DURATION
    )

    return token


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    ),
    db=Depends(get_db)
):

    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = credentials.credentials

    if len(token) != 43:
        raise HTTPException(
            status_code=401,
            detail="Invalid session"
        )

    user = await fetch_one(
        db,
        """
        SELECT c.id, c.name, c.email
        FROM auth_sessions s
        JOIN candidate c ON c.id = s.user_id
        WHERE s.token_hash = ?
        AND s.expires_at > ?
        """,
        hash_token(token),
        int(time.time())
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session"
        )

    return user


async def revoke_session(db, token: str):

    await execute(
        db,
        "DELETE FROM auth_sessions WHERE token_hash = ?",
        hash_token(token)
    )
