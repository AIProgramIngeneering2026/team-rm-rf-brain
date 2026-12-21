from sqlalchemy.orm import Session
from src.infrastructure.models import JobModel, IdempotencyKeyModel
from src.domain.job import VodClipJob, JobStatus
from typing import Optional

class JobRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, job_id: str) -> Optional[VodClipJob]:
        model = self.db.query(JobModel).filter(JobModel.id == job_id).first()
        if not model:
            return None
        job = VodClipJob(model.id)
        job.status = JobStatus(model.status)
        job.result = model.result
        job.error = model.error
        return job

    def save(self, job: VodClipJob):
        model = self.db.query(JobModel).filter(JobModel.id == job.id).first()
        if not model:
            model = JobModel(id=job.id)
            self.db.add(model)
        model.status = job.status.value
        model.result = job.result
        model.error = job.error
        self.db.commit()
        self.db.refresh(model)

    def get_idempotency_key(self, key: str):
        return self.db.query(IdempotencyKeyModel).filter(IdempotencyKeyModel.key == key).first()

    def save_idempotency_key(self, key: str, response_body: dict):
        model = IdempotencyKeyModel(key=key, response_body=response_body)
        self.db.add(model)
        self.db.commit()