import unittest
from fastapi.testclient import TestClient
from app_v5 import app

class V5RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()

    def test_v5_health(self):
        r=self.client.get("/api/v5/health")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["version"],"8.0.0")

    def test_agent_registry_contains_core_and_specialists(self):
        r=self.client.get("/api/v5/agents")
        self.assertEqual(r.status_code,200)
        ids={x["id"] for x in r.json()["agents"]}
        self.assertTrue({"JARVIS","FRIDAY","EDITH","TADASHI","STARK","VISION"}.issubset(ids))
        self.assertGreaterEqual(len(ids),14)

    def test_chat_is_disabled_by_default(self):
        import os
        old=os.environ.get("STARK_CHAT_ENABLED")
        os.environ["STARK_CHAT_ENABLED"]="false"
        try:
            r=self.client.post("/api/v5/chat",json={"agent":"JARVIS","message":"hello","provider":"local"})
            self.assertEqual(r.status_code,503)
            self.assertEqual(r.json()["detail"]["code"],"CHAT_DISABLED")
        finally:
            if old is None: os.environ.pop("STARK_CHAT_ENABLED",None)
            else: os.environ["STARK_CHAT_ENABLED"]=old

    def test_chat_rejects_unknown_agent(self):
        r=self.client.post("/api/v5/chat",json={"agent":"NOT_REAL","message":"hello","provider":"local"})
        self.assertEqual(r.status_code,400)
        self.assertEqual(r.json()["detail"]["code"],"UNKNOWN_AGENT")

    def test_chat_does_not_accept_empty_message(self):
        r=self.client.post("/api/v5/chat",json={"agent":"JARVIS","message":" "})
        self.assertEqual(r.status_code,422)

    def test_legacy_routes_are_preserved(self):
        self.assertEqual(self.client.get("/brand-intelligence").status_code,200)
        self.assertEqual(self.client.get("/compare").status_code,200)

if __name__=="__main__":
    unittest.main()
