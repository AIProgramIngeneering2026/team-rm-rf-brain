from src.tools.base import ClipTool

class UnknownOperationError(Exception):
    pass

class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, name: str, tool: ClipTool):
        self._tools[name] = tool

    def get(self, name: str) -> ClipTool:
        if name not in self._tools:
            raise UnknownOperationError(f"Unknown operation: {name}")
        return self._tools[name]
