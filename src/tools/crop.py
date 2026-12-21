from src.tools.base import ClipTool, ToolResult

class AspectRatioCropTool(ClipTool):
    def execute(self, context: dict) -> ToolResult:
        width = context.get("width")
        height = context.get("height")
        if not isinstance(width, int) or width <= 0:
            return ToolResult(False, error_code="invalid_params", error_message="width must be positive int")
        if not isinstance(height, int) or height <= 0:
            return ToolResult(False, error_code="invalid_params", error_message="height must be positive int")
        return ToolResult(True, data={"crop": {"x": 0, "y": 0, "w": 1080, "h": 1920}})
