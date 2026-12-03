
import hashlib

from fastapi import Request, HTTPException
from database import prepare

from js import Object
from pyodide.ffi import to_js


MAX_ATTEMPTS = 10
WINDOW_SECONDS = 60


def hash_key(value):
    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def reject_request():
    raise HTTPException(
        status_code=429,
        detail="Too many attempts. Please try again later.",
        headers={"Retry-After": str(WINDOW_SECONDS)}
    )


async def check_native_limit(limiter, key):

    options = to_js(
        {"key": key},
        dict_converter=Object.fromEntries
    )

    result = await limiter.limit(options)

    if not result.success:
        reject_request()


async def check_database_limit(db, key):

    attempts = await prepare(
        db,
        """
        INSERT INTO auth_rate_limits (
            rate_key,
            attempts,
            expires_at
        )
        VALUES (?, 1, unixepoch() + ?)

        ON CONFLICT(rate_key)
        DO UPDATE SET

            attempts = CASE
                WHEN expires_at <= unixepoch()
                THEN 1
                ELSE attempts + 1
            END,

            expires_at = CASE
                WHEN expires_at <= unixepoch()
                THEN unixepoch() + ?
                ELSE expires_at
            END

        WHERE expires_at <= unixepoch()
           OR attempts < ?

        RETURNING attempts
        """,
        key,
        WINDOW_SECONDS,
        WINDOW_SECONDS,
        MAX_ATTEMPTS
    ).first("attempts")

    if attempts is None:
        reject_request()


async def limit_auth(request: Request):

    env = request.scope["env"]
    db = env.DB

    ip = request.headers.get("CF-Connecting-IP")

    if not ip:
        raise HTTPException(
            status_code=503,
            detail="Unable to validate request"
        )

    ip_key = "auth:ip:" + hash_key(ip)

    # First layer: Cloudflare native limiter
    await check_native_limit(
        env.AUTH_LIMITER,
        ip_key
    )

    # Second layer: atomic D1 limiter
    await check_database_limit(
        db,
        ip_key
    )

    # Additional protection for login accounts
    if request.url.path == "/auth/login":

        data = await request.json()

        if isinstance(data, dict):

            email = data.get("email", "")

            if isinstance(email, str) and email:

                email_key = (
                    "auth:email:"
                    + hash_key(email.strip().lower())
                )

                await check_database_limit(
                    db,
                    email_key
                )
