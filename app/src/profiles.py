
import json
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from database import get_db, fetch_one, fetch_all, prepare
from sessions import get_current_user
from auth import require_test_key


router = APIRouter(
    prefix="/profiles",
    tags=["Profiles"],
    dependencies=[Depends(require_test_key)]
)


# Education schema
class EducationHistoryCreate(BaseModel):
    college_name: str
    location: str
    degree: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_present: bool = False
    passout_year: int | None = None


# Candidate profile schema
class ProfileCreate(BaseModel):
    phone: str
    location: str
    skills: str

    linkedin_url: str | None = None
    portfolio_url: str | None = None
    expected_ctc: float | None = None

    currently_employed: bool = False
    company_name: str | None = None
    designation: str | None = None
    emp_start_date: date | None = None
    emp_end_date: date | None = None
    emp_is_present: bool = False
    about_role: str | None = None

    education_history: list[EducationHistoryCreate] = Field(
        default_factory=list,
        max_length=20
    )


PROFILE_FIELDS = (
    "phone",
    "location",
    "skills",
    "linkedin_url",
    "portfolio_url",
    "expected_ctc",
    "currently_employed",
    "company_name",
    "designation",
    "emp_start_date",
    "emp_end_date",
    "emp_is_present",
    "about_role"
)


# Check candidate identity and permissions
async def require_candidate(
    user_id: int,
    user=Depends(get_current_user),
    db=Depends(get_db)
):
    if user["id"] != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    role = await fetch_one(
        db,
        """
        SELECT id FROM roles
        WHERE user_id = ? AND role_name = ?
        """,
        user_id,
        "candidate"
    )

    if not role:
        raise HTTPException(
            status_code=403,
            detail="Candidate account required"
        )

    return user


# Prepare profile data
def profile_json(profile):
    data = profile.model_dump(
        mode="json",
        exclude={"education_history"}
    )

    if not profile.currently_employed:
        for key in (
            "company_name",
            "designation",
            "emp_start_date",
            "emp_end_date",
            "about_role"
        ):
            data[key] = None

        data["emp_is_present"] = False

    elif profile.emp_is_present:
        data["emp_end_date"] = None

    return json.dumps(data)


# Prepare education history
def education_statement(db, user_id, education):

    records = []

    for item in education:
        data = item.model_dump(mode="json")

        if item.is_present:
            data["end_date"] = None

        records.append(data)

    return prepare(
        db,
        """
        INSERT INTO education_history (
            profile_id,
            college_name,
            location,
            degree,
            start_date,
            end_date,
            is_present,
            passout_year
        )
        SELECT
            p.id,
            json_extract(e.value, '$.college_name'),
            json_extract(e.value, '$.location'),
            json_extract(e.value, '$.degree'),
            json_extract(e.value, '$.start_date'),
            json_extract(e.value, '$.end_date'),
            json_extract(e.value, '$.is_present'),
            json_extract(e.value, '$.passout_year')
        FROM profiles p
        CROSS JOIN json_each(?) e
        WHERE p.user_id = ?
        """,
        json.dumps(records),
        user_id
    )


# Retrieve complete profile
async def load_profile(db, user_id):

    profile = await fetch_one(
        db,
        "SELECT * FROM profiles WHERE user_id = ?",
        user_id
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    education = await fetch_all(
        db,
        """
        SELECT
            id,
            college_name,
            location,
            degree,
            start_date,
            end_date,
            is_present,
            passout_year
        FROM education_history
        WHERE profile_id = ?
        ORDER BY id
        """,
        profile["id"]
    )

    profile["currently_employed"] = bool(
        profile["currently_employed"]
    )

    profile["emp_is_present"] = bool(
        profile["emp_is_present"]
    )

    for row in education:
        row["is_present"] = bool(row["is_present"])

    profile["education_history"] = education

    return profile


# Create profile
@router.post("/{user_id}")
async def create_profile(
    user_id: int,
    profile: ProfileCreate,
    user=Depends(require_candidate),
    db=Depends(get_db)
):

    existing = await fetch_one(
        db,
        "SELECT id FROM profiles WHERE user_id = ?",
        user_id
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Profile already exists. Use PUT to update."
        )

    columns = ", ".join(PROFILE_FIELDS)

    values = ", ".join(
        f"json_extract(?1, '$.{field}')"
        for field in PROFILE_FIELDS
    )

    statements = [
        prepare(
            db,
            f"""
            INSERT INTO profiles (
                user_id, full_name, {columns}
            )
            VALUES (?2, ?3, {values})
            """,
            profile_json(profile),
            user_id,
            user["name"]
        ),
        education_statement(
            db,
            user_id,
            profile.education_history
        )
    ]

    await db.batch(statements)

    return await load_profile(db, user_id)


# Get profile
@router.get("/{user_id}")
async def get_profile(
    user_id: int,
    user=Depends(require_candidate),
    db=Depends(get_db)
):
    return await load_profile(db, user_id)


# Update profile
@router.put("/{user_id}")
async def update_profile(
    user_id: int,
    profile: ProfileCreate,
    user=Depends(require_candidate),
    db=Depends(get_db)
):

    existing = await fetch_one(
        db,
        "SELECT id FROM profiles WHERE user_id = ?",
        user_id
    )

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Profile not found. Use POST to create."
        )

    assignments = ", ".join(
        f"{field} = json_extract(?1, '$.{field}')"
        for field in PROFILE_FIELDS
    )

    statements = [
        prepare(
            db,
            f"""
            UPDATE profiles
            SET {assignments}
            WHERE user_id = ?2
            """,
            profile_json(profile),
            user_id
        ),
        prepare(
            db,
            """
            DELETE FROM education_history
            WHERE profile_id = ?
            """,
            existing["id"]
        ),
        education_statement(
            db,
            user_id,
            profile.education_history
        )
    ]

    await db.batch(statements)

    return await load_profile(db, user_id)
