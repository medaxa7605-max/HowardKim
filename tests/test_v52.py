import os
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
import v51_routes
import v52_routes
from app_v5 import app

class V52PersistentIntelligenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ["STARK_AUTH_BOOTSTRAP_KEY"]="test-bootstrap-secret"
        os.environ["STARK_AUTH_SIGNING_SECRET"]="test-signing-secret-that-is-long-enough-32chars"
        os.environ["STARK_CHAT_ENABLED"]="false"
        cls.client=TestClient(app)

    def setUp(self):
        db_path=str(Path(self.tmp.name)/(self._testMethodName+".sqlite3"))
        v51_routes.DB=str(Path(self.tmp.name)/(self._testMethodName+"-v51.sqlite3"))
        v51_routes.init_v51_db()
        v52_routes.engine.dispose()
        v52_routes.engine=create_engine("sqlite:///"+db_path,connect_args={"check_same_thread":False})
        v52_routes.init_v52_db()

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        v52_routes.engine.dispose()
        cls.tmp.cleanup()
        for key in ("STARK_AUTH_BOOTSTRAP_KEY","STARK_AUTH_SIGNING_SECRET","STARK_CHAT_ENABLED"):
            os.environ.pop(key,None)

    def token(self,subject="dojun"):
        r=self.client.post("/api/v51/session",json={"subject":subject,"bootstrap_key":"test-bootstrap-secret"})
        self.assertEqual(r.status_code,200,r.text)
        return r.json()["access_token"]

    def auth(self,token):
        return {"Authorization":"Bearer "+token}

    def test_memory_persists_and_can_be_searched(self):
        token=self.token()
        saved=self.client.post("/api/v52/memory",headers=self.auth(token),
            json={"kind":"project","project":"STARK","content":"V5.2 persistent PostgreSQL memory and AI agent architecture","tags":["architecture","research"]})
        self.assertEqual(saved.status_code,200,saved.text)
        found=self.client.get("/api/v52/memory",headers=self.auth(token),params={"q":"PostgreSQL agent architecture"})
        self.assertEqual(len(found.json()["items"]),1)
        self.assertEqual(found.json()["items"][0]["id"],saved.json()["id"])

    def test_memory_isolation_between_users(self):
        owner=self.token("owner")
        other=self.token("otheruser")
        self.client.post("/api/v52/memory",headers=self.auth(owner),json={"content":"private research memory"})
        result=self.client.get("/api/v52/memory",headers=self.auth(other),params={"q":"private research"})
        self.assertEqual(result.json()["items"],[])

    def test_memory_export_and_delete(self):
        token=self.token()
        saved=self.client.post("/api/v52/memory",headers=self.auth(token),json={"content":"exportable item"})
        exported=self.client.get("/api/v52/memory/export",headers=self.auth(token))
        self.assertEqual(exported.json()["count"],1)
        deleted=self.client.delete("/api/v52/memory/"+saved.json()["id"],headers=self.auth(token))
        self.assertEqual(deleted.status_code,200)

    def test_memory_requires_authentication(self):
        self.assertEqual(self.client.get("/api/v52/memory",params={"q":"test"}).status_code,401)

    def test_parallel_orchestration_is_gated_when_chat_disabled(self):
        token=self.token()
        response=self.client.post("/api/v52/orchestrate",headers=self.auth(token),
            json={"task":"Analyze the unified AI architecture","agents":["TADASHI","VISION"]})
        self.assertEqual(response.status_code,503)
        self.assertEqual(response.json()["detail"]["code"],"CHAT_DISABLED")

    def test_task_history_is_user_scoped(self):
        token=self.token()
        result=self.client.get("/api/v52/tasks",headers=self.auth(token))
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["items"],[])

    def test_health_reports_persistent_backend(self):
        token=self.token()
        result=self.client.get("/api/v52/health",headers=self.auth(token))
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["database"]["status"],"connected")
        self.assertTrue(result.json()["features"]["parallel_agents"])

if __name__=="__main__":
    unittest.main()
