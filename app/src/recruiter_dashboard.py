from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from database import get_db, fetch_one, fetch_all, execute
from sessions import get_current_user

router = APIRouter(prefix="/recruiter", tags=["Recruiter dashboard"])


async def require_recruiter(user=Depends(get_current_user), db=Depends(get_db)):
    profile = await fetch_one(db, """
        SELECT user_id, company_name, contact_name, designation, company_website
        FROM recruiter_profiles
        WHERE user_id = ? AND EXISTS (
            SELECT 1 FROM roles WHERE user_id = recruiter_profiles.user_id
            AND role_name = 'recruiter'
        )
    """, user["id"])
    if profile is None:
        raise HTTPException(403, "Recruiter access required")
    return {**profile, "email": user["email"]}


class JobInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=150)
    location: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1, max_length=10000)
    salary: str = Field(default="", max_length=100)
    experience: str = Field(default="", max_length=100)
    qualification: str = Field(default="", max_length=200)
    skills: str = Field(default="", max_length=2000)
    responsibilities: str = Field(default="", max_length=4000)
    benefits: str = Field(default="", max_length=2000)
    company_about: str = Field(default="", max_length=4000)


class JobStatus(BaseModel):
    status: Literal["OPEN", "CLOSED"]


FIELDS = ("title", "location", "description", "salary", "experience",
          "qualification", "skills", "responsibilities", "benefits", "company_about")


def values(job):
    return tuple(getattr(job, field) for field in FIELDS)


async def require_owned_job(db, job_id, recruiter_id):
    row = await fetch_one(db, "SELECT id FROM jobs WHERE id = ? AND recruiter_id = ?",
                          job_id, recruiter_id)
    if row is None:
        raise HTTPException(404, "Job not found")


@router.get("/dashboard")
async def dashboard(recruiter=Depends(require_recruiter), db=Depends(get_db)):
    user_id = recruiter["user_id"]
    stats = await fetch_one(db, """
        SELECT COUNT(*) AS total,
               COALESCE(SUM(CASE WHEN status = 'OPEN' THEN 1 ELSE 0 END), 0) AS active,
               COALESCE(SUM(CASE WHEN status = 'CLOSED' THEN 1 ELSE 0 END), 0) AS closed
        FROM jobs WHERE recruiter_id = ?
    """, user_id)
    return {"profile": recruiter, "stats": stats}


@router.get("/jobs")
async def list_jobs(offset: int = 0, recruiter=Depends(require_recruiter), db=Depends(get_db)):
    if offset < 0 or offset > 1000000:
        raise HTTPException(400, "Invalid offset")
    return await fetch_all(db, """
        SELECT id, title, company, location, description, salary, experience,
               qualification, skills, responsibilities, benefits, company_about, status
        FROM jobs WHERE recruiter_id = ? ORDER BY id DESC LIMIT 50 OFFSET ?
    """, recruiter["user_id"], offset)


@router.post("/jobs", status_code=201)
async def create_job(job: JobInput, recruiter=Depends(require_recruiter), db=Depends(get_db)):
    await execute(db, """
        INSERT INTO jobs (title, location, description, salary, experience,
            qualification, skills, responsibilities, benefits, company_about,
            company, recruiter_id, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'OPEN')
    """, *values(job), recruiter["company_name"], recruiter["user_id"])
    return {"message": "Job posted successfully"}


@router.put("/jobs/{job_id}")
async def edit_job(job_id: int, job: JobInput, recruiter=Depends(require_recruiter), db=Depends(get_db)):
    user_id = recruiter["user_id"]
    await require_owned_job(db, job_id, user_id)
    await execute(db, """
        UPDATE jobs SET title = ?, location = ?, description = ?, salary = ?,
            experience = ?, qualification = ?, skills = ?, responsibilities = ?,
            benefits = ?, company_about = ? WHERE id = ? AND recruiter_id = ?
    """, *values(job), job_id, user_id)
    return {"message": "Job updated successfully"}


@router.put("/jobs/{job_id}/status")
async def update_status(job_id: int, job: JobStatus, recruiter=Depends(require_recruiter), db=Depends(get_db)):
    user_id = recruiter["user_id"]
    await require_owned_job(db, job_id, user_id)
    await execute(db, "UPDATE jobs SET status = ? WHERE id = ? AND recruiter_id = ?",
                  job.status, job_id, user_id)
    return {"message": "Job status updated"}
