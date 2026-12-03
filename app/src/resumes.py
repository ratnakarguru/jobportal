
import json
import uuid

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    UploadFile,
    File,
    Response
)

from pyodide.ffi import to_js

from database import get_db, fetch_one, execute
from profiles import require_candidate
from auth import require_test_key


router = APIRouter(
    prefix="/resume",
    tags=["Resume"],
    dependencies=[Depends(require_test_key)]
)

MAX_FILE_SIZE = 5 * 1024 * 1024


def get_storage(request: Request):
    return request.scope["env"].RESUMES


# Upload resume
@router.post("/{user_id}")
async def upload_resume(
    user_id: int,
    request: Request,
    file: UploadFile = File(...),
    user=Depends(require_candidate),
    db=Depends(get_db)
):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        contents = await file.read(MAX_FILE_SIZE + 1)
    finally:
        await file.close()

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 5 MB"
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    storage = get_storage(request)

    existing = await fetch_one(
        db,
        """
        SELECT resume_file FROM resumes
        WHERE user_id = ?
        """,
        user_id
    )

    storage_key = (
        f"resumes/{user_id}/{uuid.uuid4().hex}.pdf"
    )

    # Store binary PDF in KV
    await storage.put(
        storage_key,
        to_js(contents).buffer
    )

    # Save metadata in D1
    await execute(
        db,
        """
        INSERT INTO resumes (
            user_id,
            resume_file,
            parsed_data
        )
        VALUES (?, ?, ?)

        ON CONFLICT(user_id)
        DO UPDATE SET
            resume_file = excluded.resume_file,
            parsed_data = excluded.parsed_data
        """,
        user_id,
        storage_key,
        "{}"
    )

    # Remove previous file after successful update
    if existing and existing["resume_file"]:
        old_key = existing["resume_file"]

        if old_key.startswith(f"resumes/{user_id}/"):
            try:
                await storage.delete(old_key)
            except Exception:
                pass

    return {
        "message": "Resume uploaded successfully",
        "resume_file": storage_key,
        "parsed_resume": {},
        "parsing_status": "pending"
    }


# Retrieve resume metadata
@router.get("/{user_id}")
async def get_resume(
    user_id: int,
    user=Depends(require_candidate),
    db=Depends(get_db)
):

    resume = await fetch_one(
        db,
        """
        SELECT id, user_id, resume_file, parsed_data
        FROM resumes
        WHERE user_id = ?
        """,
        user_id
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="No resume found"
        )

    return {
        "user_id": resume["user_id"],
        "resume_id": resume["id"],
        "file_path": resume["resume_file"],
        "parsed_data": json.loads(
            resume["parsed_data"] or "{}"
        )
    }


# Download private resume
@router.get("/{user_id}/download")
async def download_resume(
    user_id: int,
    request: Request,
    user=Depends(require_candidate),
    db=Depends(get_db)
):

    resume = await fetch_one(
        db,
        """
        SELECT resume_file FROM resumes
        WHERE user_id = ?
        """,
        user_id
    )

    if not resume or not resume["resume_file"]:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    storage = get_storage(request)

    contents = await storage.get(
        resume["resume_file"],
        "arrayBuffer"
    )

    if contents is None:
        raise HTTPException(
            status_code=404,
            detail="Resume file unavailable"
        )

    return Response(
        content=contents.to_bytes(),
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                'attachment; filename="resume.pdf"',
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff"
        }
    )
