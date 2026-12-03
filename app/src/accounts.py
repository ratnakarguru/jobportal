
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from database import get_db, fetch_one
from sessions import get_current_user
from auth import UserCreate, register_user
from rate_limit import limit_auth


router = APIRouter(tags=["Accounts and Onboarding"])


class RoleCreate(BaseModel):
    role_name: str


# Verify account ownership
async def require_owner(
    user_id: int,
    user=Depends(get_current_user)
):
    if user["id"] != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return user


# Create candidate account
@router.post(
    "/users/",
    status_code=201,
    dependencies=[Depends(limit_auth)]
)
async def create_user(
    user: UserCreate,
    db=Depends(get_db)
):
    account = await register_user(user, db)

    return {
        "id": account["user_id"],
        "name": user.name.strip(),
        "email": user.email.strip().lower()
    }


# Block unrestricted user listing
@router.get("/users/")
async def get_users(
    user=Depends(get_current_user)
):
    raise HTTPException(
        status_code=403,
        detail="Administrator access required"
    )


# Get account information
@router.get("/users/{user_id}")
async def get_user(
    user_id: int,
    user=Depends(require_owner)
):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"]
    }


# Onboarding status
@router.get("/onboarding/status/{user_id}")
async def onboarding_status(
    user_id: int,
    user=Depends(require_owner),
    db=Depends(get_db)
):
    result = await fetch_one(
        db,
        """
        SELECT
            (
                SELECT role_name FROM roles
                WHERE user_id = ?1
                ORDER BY id LIMIT 1
            ) AS role,

            EXISTS (
                SELECT 1 FROM profiles
                WHERE user_id = ?1
            ) AS candidate_profile,

            EXISTS (
                SELECT 1 FROM recruiter_profiles
                WHERE user_id = ?1
            ) AS recruiter_profile,

            EXISTS (
                SELECT 1 FROM resumes
                WHERE user_id = ?1
                AND resume_file IS NOT NULL
            ) AS resume_completed
        """,
        user_id
    )

    role = result["role"]

    profile_completed = (
        result["recruiter_profile"]
        if role == "recruiter"
        else result["candidate_profile"]
    )

    return {
        "role_completed": role is not None,
        "role": role,
        "profile_completed": bool(profile_completed),
        "resume_completed": bool(
            result["resume_completed"]
        )
    }


# Confirm existing role
@router.post("/select-role/{user_id}")
async def select_role(
    user_id: int,
    role: RoleCreate,
    user=Depends(require_owner),
    db=Depends(get_db)
):
    requested_role = role.role_name.strip().lower()

    if requested_role not in ("candidate", "recruiter"):
        raise HTTPException(
            status_code=400,
            detail="Invalid role"
        )

    existing = await fetch_one(
        db,
        """
        SELECT id, role_name
        FROM roles
        WHERE user_id = ?
        ORDER BY id LIMIT 1
        """,
        user_id
    )

    if not existing:
        raise HTTPException(
            status_code=409,
            detail="Account role not configured"
        )

    if existing["role_name"] != requested_role:
        raise HTTPException(
            status_code=403,
            detail="Account role cannot be changed here"
        )

    return {
        "message": "Role saved",
        "role_id": existing["id"]
    }


# Dashboard
@router.get("/dashboard/{user_id}")
async def get_dashboard(
    user_id: int,
    user=Depends(require_owner),
    db=Depends(get_db)
):
    jobs = await fetch_one(
        db,
        """
        SELECT COUNT(*) AS total
        FROM jobs
        WHERE status = 'OPEN'
        """
    )

    applications = await fetch_one(db, """
        SELECT COUNT(*) AS total,
               COALESCE(SUM(CASE WHEN status = 'INTERVIEW' THEN 1 ELSE 0 END),0) AS interviews
        FROM applications WHERE candidate_id = ?
    """, user_id)

    return {
        "name": user["name"],
        "email": user["email"],
        "total_jobs": jobs["total"],
        "applications": applications["total"],
        "interviews": applications["interviews"]
    }
