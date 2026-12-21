import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.api.main import app
from src.infrastructure.db import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_create_job_normal():
    response = client.post(
        "/api/v1/jobs",
        headers={"Idempotency-Key": "key1"},
        json={"vod_url": "https://twitch.tv/videos/1", "sensitivity": 2.0}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "created"
    assert "id" in data

def test_get_job_not_found():
    response = client.get("/api/v1/jobs/nonexistent")
    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "job_not_found"

def test_idempotency_same_key():
    r1 = client.post(
        "/api/v1/jobs",
        headers={"Idempotency-Key": "key2"},
        json={"vod_url": "https://twitch.tv/videos/2"}
    )
    r2 = client.post(
        "/api/v1/jobs",
        headers={"Idempotency-Key": "key2"},
        json={"vod_url": "https://twitch.tv/videos/2"}
    )
    assert r1.status_code == 201
    assert r2.status_code == 200
    assert r1.json()["id"] == r2.json()["id"]

def test_cancel_job():
    r = client.post(
        "/api/v1/jobs",
        headers={"Idempotency-Key": "key3"},
        json={"vod_url": "https://twitch.tv/videos/3"}
    )
    job_id = r.json()["id"]
    cancel = client.post(f"/api/v1/jobs/{job_id}/cancel")
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "cancelled"

def test_migrations_applied():
    inspector = engine.dialect.has_table(engine.connect(), "jobs")
    assert inspector is True