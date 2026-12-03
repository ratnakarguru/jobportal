
import hashlib

from fastapi import Request, HTTPException

from js import Object
from pyodide.ffi import to_js


async def check_limit(limiter, key):
    options = to_js(
        {"key": key},
        dict_converter=Object.fromEntries
    )

    result = await limiter.limit(options)
    print(
    "AUTH_LIMIT:",
    "allowed =", result.success
    )

    if not result.success:
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Please try again later.",
            headers={"Retry-After": "60"}
        )


async def limit_auth(request: Request):

    env = request.scope["env"]
    limiter = env.AUTH_LIMITER

    ip = request.headers.get("CF-Connecting-IP")

    if not ip:
        raise HTTPException(
            status_code=503,
            detail="Unable to validate request"
        )

    # Limit authentication requests by IP
    await check_limit(
        limiter,
        f"auth:ip:{ip}"
    )

    # Also protect individual accounts during login
    if request.url.path == "/auth/login":

        data = await request.json()

        if isinstance(data, dict):
            email = data.get("email", "")

            if isinstance(email, str) and email:
                email_hash = hashlib.sha256(
                    email.strip().lower().encode()
                ).hexdigest()

                await check_limit(
                    limiter,
                    f"auth:email:{email_hash}"
                )
