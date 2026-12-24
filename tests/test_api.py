from fastapi.testclient import TestClient
from doom_ai.main import app

def test_health():
    response=TestClient(app).get("/api/v1/health")
    assert response.status_code==200
    assert response.json()["service"]=="PROJECT DOOM UNIFIED AI"

def test_agent_registry():
    response=TestClient(app).get("/api/v1/agents")
    assert response.status_code==200
    assert response.json()["count"]==18

def test_chat_disabled_by_default(monkeypatch):
    monkeypatch.setattr("doom_ai.main.CHAT_ENABLED",False)
    response=TestClient(app).post("/api/v1/chat",json={"message":"hello"})
    assert response.status_code==503
    assert response.json()["detail"]["code"]=="CHAT_DISABLED"

def test_rejects_extra_request_fields():
    response=TestClient(app).post("/api/v1/chat",json={"message":"hello","admin":True})
    assert response.status_code==422
