from fastapi.testclient import TestClient
from doom_ai.main import app as doom_app
from unified_app import app as unified_app

def test_doom_health():
    response=TestClient(doom_app).get('/api/v1/health')
    assert response.status_code==200
    assert response.json()['service']=='PROJECT DOOM UNIFIED AI'

def test_doom_agent_registry():
    response=TestClient(doom_app).get('/api/v1/agents')
    assert response.status_code==200
    assert response.json()['count']==18

def test_doom_chat_disabled_by_default(monkeypatch):
    monkeypatch.setattr('doom_ai.main.CHAT_ENABLED',False)
    response=TestClient(doom_app).post('/api/v1/chat',json={'message':'hello'})
    assert response.status_code==503
    assert response.json()['detail']['code']=='CHAT_DISABLED'

def test_unified_mounts_doom_api():
    response=TestClient(unified_app).get('/doom/api/v1/health')
    assert response.status_code==200
    assert response.json()['service']=='PROJECT DOOM UNIFIED AI'
