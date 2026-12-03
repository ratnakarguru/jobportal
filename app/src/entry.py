from fastapi import FastAPI, Request
from workers import asgi

app = FastAPI(title="Workline Backend")


@app.get("/")
async def home():
    return {"message": "Workline Backend Running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/test-db")
async def test_db(request: Request):
    env = request.scope["env"]
    result = await env.DB.prepare("SELECT 1 AS ok").first()

    return {
        "database": "Cloudflare D1",
        "connected": result is not None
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