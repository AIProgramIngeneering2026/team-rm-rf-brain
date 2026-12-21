from enum import Enum

class JobStatus(str, Enum):
    CREATED = "created"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"

class InvalidTransitionError(Exception):
    pass

class VodClipJob:
    def __init__(self, job_id: str):
        self.id = job_id
        self.status = JobStatus.CREATED
        self.result = None
        self.error = None

    def start(self):
        if self.status != JobStatus.CREATED:
            raise InvalidTransitionError(f"Cannot start from {self.status}")
        self.status = JobStatus.PROCESSING

    def finish(self, result):
        if self.status != JobStatus.PROCESSING:
            raise InvalidTransitionError(f"Cannot finish from {self.status}")
        self.status = JobStatus.DONE
        self.result = result

    def fail(self, error: str):
        if self.status not in (JobStatus.PROCESSING, JobStatus.CREATED):
            raise InvalidTransitionError(f"Cannot fail from {self.status}")
        self.status = JobStatus.FAILED
        self.error = error

    def cancel(self):
        if self.status not in (JobStatus.CREATED, JobStatus.PROCESSING):
            raise InvalidTransitionError(f"Cannot cancel from {self.status}")
        self.status = JobStatus.CANCELLED
