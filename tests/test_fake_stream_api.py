import pytest
from fastapi.testclient import TestClient
from src.fake_stream_api import app

client = TestClient(app)

def test_success():
    response = client.get("/streams/chat", params={"vod_url": "https://twitch.tv/videos/1"})
    assert response.status_code == 200
    data = response.json()
    assert "messages" in data
    assert len(data["messages"]) == 3

def test_500_error():
    response = client.get("/streams/chat", params={"vod_url": "https://twitch.tv/videos/1", "fail": "500"})
    assert response.status_code == 500

def test_404_error():
    response = client.get("/streams/chat", params={"vod_url": "https://twitch.tv/videos/1", "fail": "404"})
    assert response.status_code == 404

def test_invalid_json():
    response = client.get("/streams/chat", params={"vod_url": "https://twitch.tv/videos/1", "fail": "invalid_json"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")

def test_invalid_payload():
    response = client.get("/streams/chat", params={"vod_url": "https://twitch.tv/videos/1", "fail": "invalid_payload"})
    assert response.status_code == 200
    data = response.json()
    assert "messages" not in data