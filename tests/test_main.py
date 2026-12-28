import pytest
from fastapi.testclient import TestClient

from assistant.main import app

JOB = "We need an intern who knows Python, FastAPI and Docker. MongoDB is a plus."


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    return TestClient(app)


def test_page_opens(client):
    assert "Internship Assistant" in client.get("/").text


def test_check_in_demo_mode(client):
    data = client.post("/api/check", json={"text": JOB}).json()
    assert data["demo"] is True
    assert "Python" in data["matched"]


def test_short_and_long_text_is_refused(client):
    assert client.post("/api/check", json={"text": "  "}).status_code == 400
    assert client.post("/api/check", json={"text": "a" * 15001}).status_code == 422
