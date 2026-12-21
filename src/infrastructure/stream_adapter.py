import httpx
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

class StreamAdapterError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}")

@dataclass
class StreamChatData:
    messages: List[Dict[str, Any]]
    duration: int

class StreamApiAdapter:
    def __init__(self, base_url: str = "http://localhost:8001", timeout: float = 5.0, max_retries: int = 2, transport=None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.transport = transport  # для тестов

    def fetch_chat(self, vod_url: str) -> StreamChatData:
        url = f"{self.base_url}/streams/chat"
        client_kwargs = {"timeout": self.timeout}
        if self.transport:
            client_kwargs["transport"] = self.transport
        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(**client_kwargs) as client:
                    response = client.get(url, params={"vod_url": vod_url})
            except httpx.TimeoutException:
                last_error = StreamAdapterError("timeout", "External API timeout")
                continue
            except httpx.RequestError as e:
                last_error = StreamAdapterError("connection_error", str(e))
                continue

            # 6.2 Проверка контракта: статус и обязательные заголовки
            if response.status_code != 200:
                if response.status_code >= 500:
                    last_error = StreamAdapterError("server_error", f"HTTP {response.status_code}")
                    continue  # retry при 5xx
                raise StreamAdapterError("invalid_status", f"Unexpected status {response.status_code}")

            if "application/json" not in response.headers.get("content-type", ""):
                raise StreamAdapterError("invalid_content_type", "Expected application/json")

            # 6.3 Проверка содержимого
            try:
                data = response.json()
            except ValueError:
                raise StreamAdapterError("invalid_json", "Response is not valid JSON")

            if not isinstance(data, dict) or "messages" not in data:
                raise StreamAdapterError("invalid_payload", "Missing 'messages' field")

            messages = data["messages"]
            if not isinstance(messages, list):
                raise StreamAdapterError("invalid_payload", "'messages' must be a list")

            for msg in messages:
                if not isinstance(msg, dict) or "time" not in msg or "message" not in msg:
                    raise StreamAdapterError("invalid_payload", "Message must have 'time' and 'message'")
                if not isinstance(msg["time"], (int, float)):
                    raise StreamAdapterError("invalid_payload", "'time' must be a number")

            duration = data.get("duration", 0)
            return StreamChatData(messages=messages, duration=duration)

        # Если все попытки провалились
        if last_error:
            raise last_error
        raise StreamAdapterError("unknown_error", "Failed to fetch chat")