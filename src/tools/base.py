from abc import ABC, abstractmethod
from typing import Any

class ToolResult:
    def __init__(self, success: bool, data: Any = None, error_code: str = None, error_message: str = None):
        self.success = success
        self.data = data
        self.error_code = error_code
        self.error_message = error_message

class ClipTool(ABC):
    @abstractmethod
    def execute(self, context: dict) -> ToolResult:
        pass
