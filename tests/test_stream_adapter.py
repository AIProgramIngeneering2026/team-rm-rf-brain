import pytest
import httpx
from src.infrastructure.stream_adapter import StreamApiAdapter, StreamAdapterError

def test_success_fetch_chat():
    # 6.1 успешный вызов
    mock_data = {"messages": [{"time": 1, "message": "hi"}], "duration": 10}
    transport = httpx.MockTransport(lambda req: httpx.Response(200, json=mock_data))
    adapter = StreamApiAdapter(base_url="http://fake", transport=transport)
    result = adapter.fetch_chat("https://twitch.tv/videos/1")
    assert len(result.messages) == 1
    assert result.duration == 10

def test_invalid_status_404():
    # 6.2 контракт: статус не 200
    transport = httpx.MockTransport(lambda req: httpx.Response(404, json={"error": "not found"}))
    adapter = StreamApiAdapter(base_url="http://fake", transport=transport)
    with pytest.raises(StreamAdapterError) as exc:
        adapter.fetch_chat("https://twitch.tv/videos/1")
    assert exc.value.code == "invalid_status"

def test_invalid_content_type():
    # 6.2 контракт: неверный content-type
    transport = httpx.MockTransport(lambda req: httpx.Response(200, headers={"content-type": "text/html"}, text="<html>"))
    adapter = StreamApiAdapter(base_url="http://fake", transport=transport)
    with pytest.raises(StreamAdapterError) as exc:
        adapter.fetch_chat("https://twitch.tv/videos/1")
    assert exc.value.code == "invalid_content_type"

def test_invalid_payload_missing_messages():
    # 6.3 содержимое: нет поля messages
    transport = httpx.MockTransport(lambda req: httpx.Response(200, json={"duration": 10}))
    adapter = StreamApiAdapter(base_url="http://fake", transport=transport)
    with pytest.raises(StreamAdapterError) as exc:
        adapter.fetch_chat("https://twitch.tv/videos/1")
    assert exc.value.code == "invalid_payload"

def test_retry_after_500():
    # 6.5 retry: первый ответ 500, второй — 200
    call_count = 0
    def handler(request):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return httpx.Response(500)
        return httpx.Response(200, json={"messages": [], "duration": 10})
    transport = httpx.MockTransport(handler)
    adapter = StreamApiAdapter(base_url="http://fake", max_retries=1, transport=transport)
    result = adapter.fetch_chat("https://twitch.tv/videos/1")
    assert call_count == 2

def test_no_retry_on_404():
    # 6.5: 404 — не ретраится
    call_count = 0
    def handler(request):
        nonlocal call_count
        call_count += 1
        return httpx.Response(404)
    transport = httpx.MockTransport(handler)
    adapter = StreamApiAdapter(base_url="http://fake", max_retries=2, transport=transport)
    with pytest.raises(StreamAdapterError):
        adapter.fetch_chat("https://twitch.tv/videos/1")
    assert call_count == 1  # только одна попытка