
from fastapi import APIRouter, Depends
from database import get_db, fetch_all

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


def text_to_list(value):
    if not value:
        return []
    return [
        item.strip()
        for item in value.split(",")
        if item.strip()
    ]


@router.get("/")
async def get_jobs(db=Depends(get_db)):

    rows = await fetch_all(
        db,
        """
        SELECT * FROM jobs
        WHERE status = ?
        ORDER BY id DESC
        """,
        "OPEN"
    )

    jobs = []

    for job in rows:
        company = job["company"] or "Unknown Company"

        jobs.append({
            "id": job["id"],
            "title": job["title"],
            "company": company,
            "location": job["location"] or "India",
            "type": "Full-time",
            "salary": job["salary"] or "Not Disclosed",
            "experience": job["experience"] or "Fresher",
            "qualification": job["qualification"] or "Any Graduate",
            "description": job["description"] or "",
            "companyAbout": job["company_about"] or "",
            "posted": "Recent",
            "responsibilities": text_to_list(
                job["responsibilities"]
            ),
            "skills": text_to_list(job["skills"]),
            "benefits": text_to_list(job["benefits"]),
            "logoText": company[:2].upper()
        })

    return jobs
