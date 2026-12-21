from src.tools.base import ClipTool, ToolResult

class ChatSpikeDetectorTool(ClipTool):
    def execute(self, context: dict) -> ToolResult:
        # Ожидаем: context["messages"] = список (time, is_laugh)
        messages = context.get("messages")
        if not messages or not isinstance(messages, list):
            return ToolResult(False, error_code="invalid_params", error_message="messages must be a non-empty list")
        
        peaks = []
        for i in range(len(messages)):
            t, is_laugh = messages[i]
            if is_laugh:
                peaks.append({"time": t, "density": 1.0})
        return ToolResult(True, data={"peaks": peaks})
