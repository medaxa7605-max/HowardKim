import os
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import v51_routes
from app_v5 import app

class V51UnifiedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        v51_routes.DB=str(Path(cls.tmp.name)/"v51-test.sqlite3")
        os.environ["STARK_AUTH_BOOTSTRAP_KEY"]="test-bootstrap-secret"
        os.environ["STARK_AUTH_SIGNING_SECRET"]="test-signing-secret-that-is-long-enough-32chars"
        os.environ["STARK_CHAT_ENABLED"]="false"
        cls.client=TestClient(app)

    def setUp(self):
        v51_routes.DB=str(Path(self.tmp.name)/(self._testMethodName+".sqlite3"))
        v51_routes.init_v51_db()

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.tmp.cleanup()
        for key in ("STARK_AUTH_BOOTSTRAP_KEY","STARK_AUTH_SIGNING_SECRET","STARK_CHAT_ENABLED"):
            os.environ.pop(key,None)

    def token(self, subject="dojun"):
        r=self.client.post("/api/v51/session",json={"subject":subject,"bootstrap_key":"test-bootstrap-secret"})
        self.assertEqual(r.status_code,200,r.text)
        return r.json()["access_token"]

    def auth(self, token):
        return {"Authorization":"Bearer "+token}

    def test_health_reports_v51_integrated_modules(self):
        r=self.client.get("/api/v5/health")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["version"],"8.0.0")
        self.assertTrue(r.json()["modules"]["multi_agent"])
        self.assertTrue(r.json()["modules"]["scoped_memory"])

    def test_session_requires_bootstrap_secret(self):
        r=self.client.post("/api/v51/session",json={"subject":"dojun","bootstrap_key":"wrong"})
        self.assertEqual(r.status_code,401)

    def test_memory_requires_authentication(self):
        r=self.client.get("/api/v51/memory")
        self.assertEqual(r.status_code,401)

    def test_memory_is_scoped_to_signed_subject(self):
        token_a=self.token("dojun")
        token_b=self.token("otheruser")
        saved=self.client.post("/api/v51/memory",headers=self.auth(token_a),
            json={"kind":"project","project":"STARK","content":"V5.1 unified memory test"})
        self.assertEqual(saved.status_code,200,saved.text)
        a=self.client.get("/api/v51/memory",headers=self.auth(token_a))
        b=self.client.get("/api/v51/memory",headers=self.auth(token_b))
        self.assertEqual(len(a.json()["items"]),1)
        self.assertEqual(len(b.json()["items"]),0)

    def test_memory_can_be_deleted_by_owner(self):
        token=self.token()
        saved=self.client.post("/api/v51/memory",headers=self.auth(token),
            json={"content":"delete me","kind":"fact"})
        memory_id=saved.json()["id"]
        deleted=self.client.delete(f"/api/v51/memory/{memory_id}",headers=self.auth(token))
        self.assertEqual(deleted.status_code,200)
        self.assertEqual(len(self.client.get("/api/v51/memory",headers=self.auth(token)).json()["items"]),0)

    def test_other_user_cannot_delete_memory(self):
        owner=self.token("owner")
        other=self.token("intruder")
        saved=self.client.post("/api/v51/memory",headers=self.auth(owner),json={"content":"private","kind":"fact"})
        r=self.client.delete(f"/api/v51/memory/{saved.json()['id']}",headers=self.auth(other))
        self.assertEqual(r.status_code,404)

    def test_action_requires_approval_before_queueing(self):
        token=self.token()
        proposed=self.client.post("/api/v51/actions",headers=self.auth(token),
            json={"action":"open_url","payload":{"url":"https://example.com"}})
        self.assertEqual(proposed.status_code,200)
        self.assertEqual(proposed.json()["status"],"pending_approval")
        pending=self.client.get("/api/v51/bridge/commands",headers=self.auth(token))
        self.assertEqual(len(pending.json()["commands"]),0)
        approved=self.client.post(f"/api/v51/actions/{proposed.json()['id']}/approve",headers=self.auth(token))
        self.assertEqual(approved.status_code,200)
        commands=self.client.get("/api/v51/bridge/commands",headers=self.auth(token))
        self.assertEqual(len(commands.json()["commands"]),1)

    def test_action_payload_is_allowlisted(self):
        token=self.token()
        r=self.client.post("/api/v51/actions",headers=self.auth(token),
            json={"action":"open_url","payload":{"url":"http://localhost:8000"}})
        self.assertEqual(r.status_code,400)

    def test_approval_is_scoped_to_owner(self):
        owner=self.token("owner")
        other=self.token("intruder")
        proposed=self.client.post("/api/v51/actions",headers=self.auth(owner),
            json={"action":"show_notification","payload":{"title":"STARK","message":"Confirm"}})
        denied=self.client.post(f"/api/v51/actions/{proposed.json()['id']}/approve",headers=self.auth(other))
        self.assertEqual(denied.status_code,404)

    def test_orchestration_is_disabled_until_ai_gateway_enabled(self):
        token=self.token()
        r=self.client.post("/api/v51/orchestrate",headers=self.auth(token),
            json={"task":"Analyze this architecture","agents":["TADASHI"],"provider":"auto"})
        self.assertEqual(r.status_code,503)
        self.assertEqual(r.json()["detail"]["code"],"CHAT_DISABLED")

    def test_windows_app_proposal_is_allowlisted(self):
        token=self.token()
        ok=self.client.post("/api/v51/actions",headers=self.auth(token),
            json={"action":"open_app","payload":{"app":"notepad"}})
        self.assertEqual(ok.status_code,200,ok.text)
        bad=self.client.post("/api/v51/actions",headers=self.auth(token),
            json={"action":"open_app","payload":{"app":"powershell"}})
        self.assertEqual(bad.status_code,400)

    def test_audit_events_are_user_scoped(self):
        token_a=self.token("dojun")
        token_b=self.token("otheruser")
        self.client.post("/api/v51/memory",headers=self.auth(token_a),json={"content":"audit test"})
        a=self.client.get("/api/v51/audit",headers=self.auth(token_a))
        b=self.client.get("/api/v51/audit",headers=self.auth(token_b))
        self.assertTrue(any(x["event"]=="memory_created" for x in a.json()["events"]))
        self.assertFalse(any(x["event"]=="memory_created" for x in b.json()["events"]))

if __name__=="__main__":
    unittest.main()
