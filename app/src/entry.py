
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from workers import asgi

from jobs import router as jobs_router
from auth import router as auth_router
from profiles import router as profiles_router
from accounts import router as accounts_router
from resumes import router as resumes_router
from cleanup import cleanup_deleted_accounts
from recruiter_dashboard import router as recruiter_dashboard_router
from applications import router as applications_router


app = FastAPI(
    title="Workline Backend",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "https://worklinejob.pages.dev",
    "https://331ce82e.worklinejob.pages.dev",
    "https://worklinejob.netlify.app",
    "http://localhost:5173",
    "http://127.0.0.1:5173"
],
    allow_credentials=False,
    allow_methods=[
        "GET", "POST", "PUT", "DELETE", "OPTIONS"
    ],
    allow_headers=[
        "Authorization", "Content-Type"
    ]
)


app.include_router(jobs_router)
app.include_router(auth_router)
app.include_router(profiles_router)
app.include_router(accounts_router)
app.include_router(resumes_router)
app.include_router(recruiter_dashboard_router)
app.include_router(applications_router)


@app.get("/")
async def home():
    return {
        "message": "Workline Backend Running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


class Default(asgi.entrypoint(app)):

    async def scheduled(self, controller, env, ctx):
        await cleanup_deleted_accounts(env)