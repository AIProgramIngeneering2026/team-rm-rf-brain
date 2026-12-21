import pytest
from src.domain.job import VodClipJob, JobStatus
from src.domain.registry import ToolRegistry, UnknownOperationError
from src.domain.dispatcher import JobDispatcher
from src.tools.chat_spike import ChatSpikeDetectorTool
from src.tools.crop import AspectRatioCropTool

def test_dispatcher_unknown_operation():
    registry = ToolRegistry()
    dispatcher = JobDispatcher(registry)
    job = VodClipJob("1")
    dispatcher.run(job, "unknown_op", {})
    assert job.status == JobStatus.FAILED

def test_dispatcher_success():
    registry = ToolRegistry()
    registry.register("chat", ChatSpikeDetectorTool())
    dispatcher = JobDispatcher(registry)
    job = VodClipJob("1")
    dispatcher.run(job, "chat", {"messages": [(1, True), (2, False)]})
    assert job.status == JobStatus.DONE
    assert job.result is not None
