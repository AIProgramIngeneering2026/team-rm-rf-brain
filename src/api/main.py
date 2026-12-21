from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from src.infrastructure.db import get_db
from src.infrastructure.repository import JobRepository
from src.domain.job import VodClipJob, JobStatus, InvalidTransitionError
from pydantic import BaseModel
from typing import Optional
from fastapi import Response

app = FastAPI(title="Clip Forge API", version="1.0.0")

class CreateJobRequest(BaseModel):
    vod_url: str
    sensitivity: float = 2.0

class JobResponse(BaseModel):
    id: str
    status: str
    result: Optional[dict] = None
    error: Optional[str] = None

def error_response(code: str, message: str, status_code: int):
    raise HTTPException(status_code=status_code, detail={"error": {"code": code, "message": message}})

@app.post("/api/v1/jobs", response_model=JobResponse, status_code=201)
def create_job(req: CreateJobRequest, response: Response, idempotency_key: str = Header(..., alias="Idempotency-Key"), db: Session = Depends(get_db)):
    repo = JobRepository(db)
    existing = repo.get_idempotency_key(idempotency_key)
    if existing:
        response.status_code = 200
        return existing.response_body

    job_id = f"job_{abs(hash(req.vod_url + idempotency_key)) % 1000000}"
    job = VodClipJob(job_id)
    repo.save(job)

    response_body = {"id": job.id, "status": job.status.value, "result": None, "error": None}
    repo.save_idempotency_key(idempotency_key, response_body)
    return response_body

@app.get("/api/v1/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    repo = JobRepository(db)
    job = repo.get(job_id)
    if not job:
        error_response("job_not_found", "Job not found", 404)
    return {"id": job.id, "status": job.status.value, "result": job.result, "error": job.error}

@app.post("/api/v1/jobs/{job_id}/cancel")
def cancel_job(job_id: str, db: Session = Depends(get_db)):
    repo = JobRepository(db)
    job = repo.get(job_id)
    if not job:
        error_response("job_not_found", "Job not found", 404)
    try:
        job.cancel()
        repo.save(job)
        return {"id": job.id, "status": job.status.value}
    except InvalidTransitionError as e:
        error_response("invalid_transition", str(e), 409)