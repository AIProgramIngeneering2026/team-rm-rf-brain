import pytest
from src.domain.job import VodClipJob, JobStatus, InvalidTransitionError

def test_job_normal_flow():
    job = VodClipJob("1")
    assert job.status == JobStatus.CREATED
    job.start()
    assert job.status == JobStatus.PROCESSING
    job.finish({"clips": []})
    assert job.status == JobStatus.DONE

def test_job_double_start_forbidden():
    job = VodClipJob("1")
    job.start()
    with pytest.raises(InvalidTransitionError):
        job.start()  # З1: Двойная работа

def test_job_cancel_then_finish_forbidden():
    job = VodClipJob("1")
    job.cancel()
    with pytest.raises(InvalidTransitionError):
        job.finish({})  # З3: Отменённое стало готовым

def test_job_fail_then_finish_forbidden():
    job = VodClipJob("1")
    job.start()
    job.fail("err")
    with pytest.raises(InvalidTransitionError):
        job.finish({})  # З4: Два итога

def test_job_finish_without_start_forbidden():
    job = VodClipJob("1")
    with pytest.raises(InvalidTransitionError):
        job.finish({})  # З5: Успех без работы

def test_job_finish_then_start_forbidden():
    job = VodClipJob("1")
    job.start()
    job.finish({})
    with pytest.raises(InvalidTransitionError):
        job.start()  # З6: Повтор успешного

# новый параметризованный тест

@pytest.mark.parametrize("start_status, action, expected_status", [
    (JobStatus.CREATED, "start", JobStatus.PROCESSING),
    (JobStatus.PROCESSING, "finish", JobStatus.DONE),
    (JobStatus.PROCESSING, "fail", JobStatus.FAILED),
    (JobStatus.CREATED, "cancel", JobStatus.CANCELLED),
    (JobStatus.PROCESSING, "cancel", JobStatus.CANCELLED),
])
def test_job_valid_transitions(start_status, action, expected_status):
    job = VodClipJob("test-id")
    job.status = start_status
    if action == "start":
        job.start()
    elif action == "finish":
        job.finish({"clips": []})
    elif action == "fail":
        job.fail("some error")
    elif action == "cancel":
        job.cancel()
    assert job.status == expected_status

@pytest.mark.parametrize("start_status, action", [
    (JobStatus.DONE, "start"),
    (JobStatus.FAILED, "start"),
    (JobStatus.CANCELLED, "finish"),
    (JobStatus.CREATED, "finish"),
])
def test_job_invalid_transitions(start_status, action):
    job = VodClipJob("test-id")
    job.status = start_status
    with pytest.raises(InvalidTransitionError):
        if action == "start":
            job.start()
        elif action == "finish":
            job.finish({})