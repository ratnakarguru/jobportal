import hmac
from fastapi import FastAPI, Request, Depends, HTTPException
from workers import asgi

from database import get_db, fetch_all
from fastapi.middleware.cors import CORSMiddleware
from jobs import router as jobs_router
from security import hash_password, verify_password
from auth import router as auth_router
from profiles import router as profiles_router
from accounts import router as accounts_router
from resumes import router as resumes_router

app = FastAPI(title="Workline Backend")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://worklinejob.netlify.app",
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"]
)
app.include_router(jobs_router)
app.include_router(auth_router)
app.include_router(profiles_router)
app.include_router(accounts_router)
app.include_router(resumes_router)


@app.get("/")
async def home():
    return {"message": "Workline Backend Running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/test-db")
async def test_db(db=Depends(get_db)):
    expected_tables = {
        "candidate",
        "roles",
        "recruiter_profiles",
        "profiles",
        "education_history",
        "resumes",
        "jobs"
    }

    rows = await fetch_all(
        db,
        "SELECT name FROM sqlite_schema WHERE type = ?",
        "table"
    )

    existing_tables = {row["name"] for row in rows}

    ready = expected_tables.issubset(existing_tables)

    if not ready:
        raise HTTPException(
            status_code=503,
            detail="Database schema incomplete"
        )

    return {
        "database": "Cloudflare D1",
        "connected": True,
        "schema_ready": True,
        "tables_verified": 7
    }


@app.get("/test-kv")
async def test_kv(request: Request):
    env = request.scope["env"]

    await env.RESUMES.get("health-check")

    return {
        "storage": "Cloudflare KV",
        "connected": True
    }


Default = asgi.entrypoint(app)


@app.post("/test-auth/{operation}")
async def test_auth(operation: str, request: Request):

    expected = getattr(
        request.scope["env"],
        "AUTH_TEST_KEY",
        ""
    )

    supplied = request.headers.get("X-Test-Key", "")

    if not expected or not hmac.compare_digest(
        str(expected), supplied
    ):
        raise HTTPException(
            status_code=403,
            detail="Forbidden"
        )

    password = "workline-test-only-2026"

    if operation == "hash":
        hashed = hash_password(password)

        return {
            "algorithm": "Argon2id",
            "hashing": hashed.startswith("$argon2id$")
        }

    if operation == "verify":
        test_hash = (
            "$argon2id$v=19$m=19456,t=2,p=1$"
            "Glt/In+U2fUIupVqh/iu7w$"
            "/+3u7UO3M7TvvCokH1RZybQHg6lwu3Yyo0/1xCO6mDM"
        )

        return {
            "verification": verify_password(
                password, test_hash
            )
        }

    raise HTTPException(status_code=404)
