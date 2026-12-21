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
﻿
:skull:РАБОТЫ НЕ БЫВАЕТ МАЛО
типок Крысок
.taragi
 
 
 
 
 
 
1/?
