from src.domain.job import VodClipJob, JobStatus, InvalidTransitionError
from src.domain.registry import ToolRegistry, UnknownOperationError
from src.tools.base import ToolResult

class JobDispatcher:
    def __init__(self, registry: ToolRegistry):
        self.registry = registry

    def run(self, job: VodClipJob, operation: str, context: dict):
        job.start()
        try:
            tool = self.registry.get(operation)
        except UnknownOperationError as e:
            job.fail(str(e))
            return
        result: ToolResult = tool.execute(context)
        if result.success:
            job.finish(result.data)
        else:
            job.fail(result.error_message or "tool_failed")
