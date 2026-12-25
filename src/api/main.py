import uuid
import logging
from fastapi import FastAPI, Depends, HTTPException, Header, Request, Response
from sqlalchemy.orm import Session
from src.infrastructure.db import get_db
from src.infrastructure.repository import JobRepository
from src.domain.job import VodClipJob, JobStatus, InvalidTransitionError
from src.api.logging_config import setup_logging
from pydantic import BaseModel
from typing import Optional

setup_logging()
logger = logging.getLogger("clipforge")

app = FastAPI(title="Clip Forge API", version="1.0.0")


@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    request.state.correlation_id = correlation_id
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response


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
def create_job(
    req: CreateJobRequest,
    response: Response,
    request: Request,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    db: Session = Depends(get_db),
):
    correlation_id = getattr(request.state, "correlation_id", None)
    repo = JobRepository(db)
    existing = repo.get_idempotency_key(idempotency_key)
    if existing:
        response.status_code = 200
        logger.info(
            "Job already exists (idempotent)",
            extra={
                "correlation_id": correlation_id,
                "job_id": existing.response_body.get("id"),
                "operation": "create_job",
                "outcome": "idempotent",
            },
        )
        return existing.response_body

    job_id = f"job_{abs(hash(req.vod_url + idempotency_key)) % 1000000}"
    job = VodClipJob(job_id)
    repo.save(job)

    response_body = {"id": job.id, "status": job.status.value, "result": None, "error": None}
    repo.save_idempotency_key(idempotency_key, response_body)
    logger.info(
        "Job created",
        extra={
            "correlation_id": correlation_id,
            "job_id": job.id,
            "operation": "create_job",
            "outcome": "created",
        },
    )
    return response_body


@app.get("/api/v1/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, request: Request, db: Session = Depends(get_db)):
    correlation_id = getattr(request.state, "correlation_id", None)
    repo = JobRepository(db)
    job = repo.get(job_id)
    if not job:
        logger.warning(
            "Job not found",
            extra={
                "correlation_id": correlation_id,
                "job_id": job_id,
                "operation": "get_job",
                "error_code": "job_not_found",
            },
        )
        error_response("job_not_found", "Job not found", 404)
    logger.info(
        "Job fetched",
        extra={
            "correlation_id": correlation_id,
            "job_id": job.id,
            "operation": "get_job",
            "outcome": job.status.value,
        },
    )
    return {"id": job.id, "status": job.status.value, "result": job.result, "error": job.error}


@app.post("/api/v1/jobs/{job_id}/cancel")
def cancel_job(job_id: str, request: Request, db: Session = Depends(get_db)):
    correlation_id = getattr(request.state, "correlation_id", None)
    repo = JobRepository(db)
    job = repo.get(job_id)
    if not job:
        logger.warning(
            "Job not found for cancel",
            extra={
                "correlation_id": correlation_id,
                "job_id": job_id,
                "operation": "cancel_job",
                "error_code": "job_not_found",
            },
        )
        error_response("job_not_found", "Job not found", 404)
    try:
        job.cancel()
        repo.save(job)
        logger.info(
            "Job cancelled",
            extra={
                "correlation_id": correlation_id,
                "job_id": job.id,
                "operation": "cancel_job",
                "outcome": "cancelled",
            },
        )
        return {"id": job.id, "status": job.status.value}
    except InvalidTransitionError as e:
        logger.warning(
            "Invalid transition",
            extra={
                "correlation_id": correlation_id,
                "job_id": job_id,
                "operation": "cancel_job",
                "error_code": "invalid_transition",
            },
        )
        error_response("invalid_transition", str(e), 409)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    try:
        db.execute("SELECT 1")
        return {"status": "ready"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail={"error": {"code": "db_unavailable", "message": "Database is not available"}},
        )