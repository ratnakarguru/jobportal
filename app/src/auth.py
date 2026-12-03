
import hmac
import re

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
    Header
)

from pydantic import BaseModel, Field

from database import get_db, fetch_one, prepare
from security import hash_password, verify_password
from sessions import (
    create_session,
    get_current_user,
    revoke_session,
    bearer_scheme
)
from rate_limit import limit_auth
from rate_limit import check_database_limit

# Temporary protection during migration
async def require_test_key(
    request: Request,
    x_test_key: str = Header(default="")
):
    expected = getattr(
        request.scope["env"],
        "AUTH_TEST_KEY",
        ""
    )

    if not expected or not hmac.compare_digest(
        str(expected).encode(),
        x_test_key.encode()
    ):
        raise HTTPException(
            status_code=403,
            detail="Migration testing only"
        )


router = APIRouter(
    tags=["Authentication"],
    dependencies=[Depends(require_test_key)]
)


# Request schemas
class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=100)
    password: str = Field(min_length=15, max_length=128)


class RecruiterCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=150)
    contact_name: str = Field(min_length=1, max_length=100)
    designation: str | None = Field(default=None, max_length=100)
    company_website: str | None = Field(default=None, max_length=255)
    email: str = Field(max_length=100)
    password: str = Field(min_length=15, max_length=128)


class Login(BaseModel):
    email: str = Field(max_length=100)
    password: str = Field(min_length=1, max_length=128)


def normalize_email(email):
    email = email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=400,
            detail="Invalid email address"
        )

    return email


async def check_email(db, email):
    existing = await fetch_one(
        db,
        "SELECT id FROM candidate WHERE email = ?",
        email
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )


async def save_account(db, statements, email):
    try:
        await db.batch(statements)
    except Exception:
        await check_email(db, email)

        raise HTTPException(
            status_code=500,
            detail="Unable to create account"
        )

    return await fetch_one(
        db,
        "SELECT id FROM candidate WHERE email = ?",
        email
    )


# Candidate registration
@router.post(
    "/auth/register",
    status_code=201,
    dependencies=[Depends(limit_auth)]
)
async def register_user(
    user: UserCreate,
    db=Depends(get_db)
):
    email = normalize_email(user.email)

    await check_email(db, email)

    hashed = hash_password(user.password)

    statements = [
        prepare(
            db,
            """
            INSERT INTO candidate
            (name, email, password)
            VALUES (?, ?, ?)
            """,
            user.name.strip(),
            email,
            hashed
        ),
        prepare(
            db,
            """
            INSERT INTO roles (user_id, role_name)
            VALUES (
                (SELECT id FROM candidate WHERE email = ?),
                'candidate'
            )
            """,
            email
        )
    ]

    account = await save_account(db, statements, email)

    return {
        "message": "User registered successfully",
        "user_id": account["id"]
    }


# Recruiter registration
@router.post(
    "/recruiters",
    status_code=201,
    dependencies=[Depends(limit_auth)]
)
async def register_recruiter(
    recruiter: RecruiterCreate,
    db=Depends(get_db)
):
    email = normalize_email(recruiter.email)

    await check_email(db, email)

    hashed = hash_password(recruiter.password)

    statements = [
        prepare(
            db,
            """
            INSERT INTO candidate
            (name, email, password)
            VALUES (?, ?, ?)
            """,
            recruiter.contact_name.strip(),
            email,
            hashed
        ),
        prepare(
            db,
            """
            INSERT INTO roles (user_id, role_name)
            VALUES (
                (SELECT id FROM candidate WHERE email = ?),
                'recruiter'
            )
            """,
            email
        ),
        prepare(
            db,
            """
            INSERT INTO recruiter_profiles
            (
                user_id,
                company_name,
                contact_name,
                designation,
                company_website
            )
            VALUES (
                (SELECT id FROM candidate WHERE email = ?),
                ?, ?, NULLIF(?, ''), NULLIF(?, '')
            )
            """,
            email,
            recruiter.company_name.strip(),
            recruiter.contact_name.strip(),
            recruiter.designation or "",
            recruiter.company_website or ""
        )
    ]

    account = await save_account(db, statements, email)

    return {
        "message": "Recruiter registered successfully",
        "user_id": account["id"]
    }


# Login for candidates and recruiters
@router.post(
    "/auth/login",
    dependencies=[Depends(limit_auth)]
)
async def login(
    user: Login,
    response: Response,
    db=Depends(get_db)
):
    email = normalize_email(user.email)

    existing = await fetch_one(
        db,
        """
        SELECT c.id, c.name, c.email, c.password,
               r.role_name
        FROM candidate c
        LEFT JOIN roles r ON c.id = r.user_id
        WHERE c.email = ?
        ORDER BY r.id
        LIMIT 1
        """,
        email
    )

    if not existing or not verify_password(
        user.password,
        existing["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = await create_session(
        db,
        existing["id"]
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "message": "Login successful",
        "user_id": existing["id"],
        "name": existing["name"],
        "email": existing["email"],
        "role": existing["role_name"],
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 86400
    }


# Get authenticated account
@router.get("/auth/me")
async def current_user(
    user=Depends(get_current_user),
    db=Depends(get_db)
):
    role = await fetch_one(
        db,
        """
        SELECT role_name FROM roles
        WHERE user_id = ?
        ORDER BY id
        LIMIT 1
        """,
        user["id"]
    )

    return {
        "user_id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": role["role_name"] if role else None
    }


# Logout
@router.post("/auth/logout")
async def logout(
    user=Depends(get_current_user),
    credentials=Depends(bearer_scheme),
    db=Depends(get_db)
):
    await revoke_session(
        db,
        credentials.credentials
    )

    return {
        "message": "Logout successful"
    }



class PasswordChange(BaseModel):
    current_password: str = Field(
        min_length=1, max_length=128
    )

    new_password: str = Field(
        min_length=15, max_length=128
    )


@router.post(
    "/auth/change-password",
    dependencies=[Depends(limit_auth)]
)
async def change_password(
    data: PasswordChange,
    user=Depends(get_current_user),
    db=Depends(get_db)
):

    await check_database_limit(
        db,
        f"password-change:{user['id']}"
    )

    account = await fetch_one(
        db,
        """
        SELECT password
        FROM candidate
        WHERE id = ?
        """,
        user["id"]
    )

    if not account or not verify_password(
        data.current_password,
        account["password"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect"
        )

    if data.current_password == data.new_password:
        raise HTTPException(
            status_code=400,
            detail="Choose a different password"
        )

    new_hash = hash_password(data.new_password)

    results = await db.batch([
        prepare(
            db,
            """
            UPDATE candidate
            SET password = ?
            WHERE id = ? AND password = ?
            """,
            new_hash,
            user["id"],
            account["password"]
        ),
        prepare(
            db,
            """
            DELETE FROM auth_sessions
            WHERE user_id = ?
            AND EXISTS (
                SELECT 1 FROM candidate
                WHERE id = ? AND password = ?
            )
            """,
            user["id"],
            user["id"],
            new_hash
        )
    ])

    if results[0].meta.changes != 1:
        raise HTTPException(
            status_code=409,
            detail="Password changed concurrently. Please log in again."
        )

    return {
        "message": "Password changed successfully"
    }

class AccountDelete(BaseModel):
    password: str = Field(
        min_length=1,
        max_length=128
    )



@router.post(
    "/auth/delete-account",
    dependencies=[Depends(limit_auth)]
)
async def delete_account(
    data: AccountDelete,
    user=Depends(get_current_user),
    db=Depends(get_db)
):

    user_id = user["id"]

    await check_database_limit(
        db,
        f"account-delete:{user_id}"
    )

    account = await fetch_one(
        db,
        "SELECT password FROM candidate WHERE id = ?",
        user_id
    )

    if not account or not verify_password(
        data.password,
        account["password"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Incorrect password"
        )

    await db.batch([
        prepare(
            db,
            """
            INSERT INTO account_deletion_queue
                (user_id, created_at, next_attempt_at)
            SELECT id, unixepoch(), unixepoch() + 600
            FROM candidate
            WHERE id = ? AND password = ?
            """,
            user_id,
            account["password"]
        ),
        prepare(
            db,
            """
            DELETE FROM candidate
            WHERE id = ? AND password = ?
            """,
            user_id,
            account["password"]
        )
    ])

    # Verify that the account was deleted
    remaining = await fetch_one(
        db,
        "SELECT id FROM candidate WHERE id = ?",
        user_id
    )

    if remaining is not None:
        raise HTTPException(
            status_code=409,
            detail="Account deletion unsuccessful"
        )

    return {
        "message": "Account deleted. File cleanup scheduled."
    }
