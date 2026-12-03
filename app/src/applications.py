from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from database import get_db, fetch_one, fetch_all, execute
from sessions import get_current_user
from recruiter_dashboard import require_recruiter

router = APIRouter(tags=['Applications'])

async def candidate_only(user=Depends(get_current_user), db=Depends(get_db)):
    role = await fetch_one(db, 'SELECT role_name FROM roles WHERE user_id=? ORDER BY id LIMIT 1', user['id'])
    if not role or role['role_name'] != 'candidate':
        raise HTTPException(403, 'Candidate access required')
    return user

class ApplyInput(BaseModel):
    consent: Literal[True]

@router.post('/applications/{job_id}', status_code=201)
async def apply(job_id: int, body: ApplyInput, user=Depends(candidate_only), db=Depends(get_db)):
    uid = user['id']
    existing = await fetch_one(db, 'SELECT id FROM applications WHERE job_id=? AND candidate_id=?', job_id, uid)
    if existing:
        raise HTTPException(409, 'You already applied for this job. Check My Applications.')
    job = await fetch_one(db, 'SELECT id FROM jobs WHERE id=? AND recruiter_id IS NOT NULL AND status=\'OPEN\'', job_id)
    if not job:
        raise HTTPException(404, 'This job is closed or not accepting online applications.')
    ready = await fetch_one(db, '''SELECT EXISTS(SELECT 1 FROM profiles WHERE user_id=?1) AS profile,
        EXISTS(SELECT 1 FROM resumes WHERE user_id=?1 AND resume_file LIKE ('resumes/' || ?1 || '/%')) AS resume''', uid)
    if not ready['profile'] or not ready['resume']:
        raise HTTPException(409, 'Complete your candidate profile and upload a PDF resume first.')
    # Recheck conditions within the INSERT to prevent races with closing a job or deleting an account.
    await execute(db, '''INSERT INTO applications(job_id,candidate_id)
        SELECT j.id, c.id FROM jobs j JOIN candidate c ON c.id=?1
        WHERE j.id=?2 AND j.status='OPEN' AND j.recruiter_id IS NOT NULL
        AND EXISTS(SELECT 1 FROM profiles WHERE user_id=c.id)
        AND EXISTS(SELECT 1 FROM resumes WHERE user_id=c.id AND resume_file LIKE ('resumes/' || c.id || '/%'))
        ON CONFLICT(job_id,candidate_id) DO NOTHING''', uid, job_id)
    saved = await fetch_one(db, 'SELECT id,status FROM applications WHERE job_id=? AND candidate_id=?', job_id, uid)
    if not saved:
        raise HTTPException(409, 'Job or profile changed. Refresh and try again.')
    return {'message':'Application recorded successfully', 'application_id': saved['id'], 'status':saved['status']}

@router.get('/applications/me')
async def my_applications(response: Response, offset: int=Query(0,ge=0,le=1000000), user=Depends(candidate_only), db=Depends(get_db)):
    response.headers['Cache-Control']='private, no-store'
    return await fetch_all(db, '''SELECT a.id,a.job_id,a.status,a.applied_at,a.updated_at,a.interview_at,a.interview_details,
        j.title,j.company,j.location,j.status AS job_status
        FROM applications a JOIN jobs j ON j.id=a.job_id WHERE a.candidate_id=? ORDER BY a.id DESC LIMIT 50 OFFSET ?''', user['id'],offset)

@router.put('/applications/me/{application_id}/withdraw')
async def withdraw(application_id:int,user=Depends(candidate_only),db=Depends(get_db)):
    uid=user['id']
    row=await fetch_one(db,'SELECT status FROM applications WHERE id=? AND candidate_id=?',application_id,uid)
    if not row: raise HTTPException(404,'Application not found')
    if row['status'] not in ('APPLIED','SHORTLISTED','INTERVIEW','WITHDRAWN'):
        raise HTTPException(409,'This application is already finalized')
    await execute(db,'''UPDATE applications SET status='WITHDRAWN',interview_at=NULL,interview_details=NULL,
        updated_at=strftime('%Y-%m-%dT%H:%M:%SZ','now') WHERE id=? AND candidate_id=? AND status IN ('APPLIED','SHORTLISTED','INTERVIEW')''',application_id,uid)
    final=await fetch_one(db,'SELECT status FROM applications WHERE id=? AND candidate_id=?',application_id,uid)
    if not final or final['status']!='WITHDRAWN': raise HTTPException(409,'Application changed; refresh first')
    return {'message':'Application withdrawn'}

@router.get('/recruiter/applications')
async def applicants(response:Response,offset:int=Query(0,ge=0,le=1000000),recruiter=Depends(require_recruiter),db=Depends(get_db)):
    response.headers['Cache-Control']='private, no-store'
    # Withdrawn records retain status and job title but no candidate contact/profile data.
    return await fetch_all(db,'''SELECT a.id,a.job_id,a.status,a.applied_at,a.updated_at,a.interview_at,a.interview_details,j.title,
        CASE WHEN a.status!='WITHDRAWN' THEN c.name END AS name,
        CASE WHEN a.status!='WITHDRAWN' THEN c.email END AS email,
        CASE WHEN a.status!='WITHDRAWN' THEN p.location END AS location,
        CASE WHEN a.status!='WITHDRAWN' THEN p.skills END AS skills,
        CASE WHEN a.status!='WITHDRAWN' AND r.resume_file IS NOT NULL THEN 1 ELSE 0 END AS has_resume
        FROM applications a JOIN jobs j ON j.id=a.job_id JOIN candidate c ON c.id=a.candidate_id
        LEFT JOIN profiles p ON p.user_id=c.id LEFT JOIN resumes r ON r.user_id=c.id
        WHERE j.recruiter_id=? ORDER BY a.id DESC LIMIT 50 OFFSET ?''',recruiter['user_id'],offset)

class StatusInput(BaseModel):
    status: Literal['APPLIED','SHORTLISTED','REJECTED','INTERVIEW','HIRED']
    interview_at: datetime | None = None
    interview_details: str | None = Field(None,max_length=1000)

@router.put('/recruiter/applications/{application_id}/status')
async def change_status(application_id:int,body:StatusInput,recruiter=Depends(require_recruiter),db=Depends(get_db)):
    uid=recruiter['user_id']
    row=await fetch_one(db,'''SELECT a.status FROM applications a JOIN jobs j ON j.id=a.job_id
        WHERE a.id=? AND j.recruiter_id=?''',application_id,uid)
    if not row: raise HTTPException(404,'Application not found')
    if row['status']=='WITHDRAWN': raise HTTPException(409,'Candidate withdrew this application')
    when=details=None
    if body.status=='INTERVIEW':
        if not body.interview_at or body.interview_at.utcoffset() is None:
            raise HTTPException(422,'Interview date must include a timezone')
        dt=body.interview_at.astimezone(timezone.utc)
        if dt<=datetime.now(timezone.utc): raise HTTPException(422,'Choose a future interview date')
        details=(body.interview_details or '').strip()
        if not details: raise HTTPException(422,'Enter interview location or meeting instructions')
        when=dt.isoformat().replace('+00:00','Z')
    await execute(db,'''UPDATE applications SET status=?,interview_at=?,interview_details=?,updated_at=strftime('%Y-%m-%dT%H:%M:%SZ','now')
        WHERE id=? AND status!='WITHDRAWN' AND EXISTS(SELECT 1 FROM jobs WHERE id=applications.job_id AND recruiter_id=?)''',body.status,when,details,application_id,uid)
    final=await fetch_one(db,'''SELECT a.status FROM applications a JOIN jobs j ON j.id=a.job_id WHERE a.id=? AND j.recruiter_id=?''',application_id,uid)
    if not final or final['status']!=body.status: raise HTTPException(409,'Application changed; refresh first')
    return {'message':'Application status updated'}

@router.get('/recruiter/applications/{application_id}/resume')
async def resume(application_id:int,request:Request,recruiter=Depends(require_recruiter),db=Depends(get_db)):
    row=await fetch_one(db,'''SELECT a.candidate_id,r.resume_file FROM applications a JOIN jobs j ON j.id=a.job_id
        JOIN resumes r ON r.user_id=a.candidate_id WHERE a.id=? AND j.recruiter_id=? AND a.status!='WITHDRAWN' ''',application_id,recruiter['user_id'])
    if not row or not row['resume_file'] or not row['resume_file'].startswith(f"resumes/{row['candidate_id']}/"):
        raise HTTPException(404,'Resume unavailable')
    contents=await request.scope['env'].RESUMES.get(row['resume_file'],'arrayBuffer')
    if contents is None: raise HTTPException(404,'Resume file unavailable')
    return Response(content=contents.to_bytes(),media_type='application/pdf',headers={
        'Content-Disposition':'attachment; filename="applicant-resume.pdf"','Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'})
