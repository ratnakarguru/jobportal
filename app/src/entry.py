
from fastapi import FastAPI, Request, Depends, HTTPException
from workers import asgi

from database import get_db, fetch_all
from jobs import router as jobs_router
from security import hash_password, verify_password

app = FastAPI(title="Workline Backend")
app.include_router(jobs_router)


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
