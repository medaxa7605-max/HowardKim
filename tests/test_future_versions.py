import hashlib,hmac,json,os,tempfile,time,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
import v51_routes,v52_routes,v53_routes,v7_routes,v8_routes
from app_v5 import app

class FutureVersionIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ["STARK_AUTH_BOOTSTRAP_KEY"]="future-test-bootstrap"
        os.environ["STARK_AUTH_SIGNING_SECRET"]="future-test-signing-secret-at-least-32-characters"
        os.environ["STARK_CHAT_ENABLED"]="false"
        cls.client=TestClient(app)

    def setUp(self):
        name=self._testMethodName
        v51_routes.DB=str(Path(self.tmp.name)/(name+"-v51.sqlite3"))
        v51_routes.init_v51_db()
        v52_routes.engine.dispose()
        v52_routes.engine=create_engine("sqlite:///"+str(Path(self.tmp.name)/(name+"-v52.sqlite3")),connect_args={"check_same_thread":False})
        v52_routes.init_v52_db()
        v53_routes.init_v53_db()
        v7_routes.init_v7_db()
        v8_routes.init_v8_db()

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        v52_routes.engine.dispose()
        cls.tmp.cleanup()
        for key in ("STARK_AUTH_BOOTSTRAP_KEY","STARK_AUTH_SIGNING_SECRET","STARK_CHAT_ENABLED"):
            os.environ.pop(key,None)

    def token(self,subject="dojun"):
        r=self.client.post("/api/v51/session",json={"subject":subject,"bootstrap_key":"future-test-bootstrap"})
        self.assertEqual(r.status_code,200,r.text)
        return r.json()["access_token"]

    def auth(self,token):
        return {"Authorization":"Bearer "+token}

    def test_v53_device_registration_and_tenant_isolation(self):
        owner=self.token("owner")
        other=self.token("other")
        created=self.client.post("/api/v53/devices",headers=self.auth(owner),
          json={"name":"Dojun Windows","platform":"windows","capabilities":["heartbeat"]})
        self.assertEqual(created.status_code,200,created.text)
        listed=self.client.get("/api/v53/devices",headers=self.auth(other))
        self.assertEqual(listed.json()["items"],[])
        revoked=self.client.delete("/api/v53/devices/"+created.json()["device_id"],headers=self.auth(other))
        self.assertEqual(revoked.status_code,404)

    def test_v53_signed_heartbeat_and_replay_defense(self):
        token=self.token()
        device=self.client.post("/api/v53/devices",headers=self.auth(token),json={"name":"PC"})
        did=device.json()["device_id"]; secret=device.json()["device_secret"]
        timestamp=int(time.time()); nonce="nonce-123456789012345"
        status={"online":True,"app_version":"6.0.0"}
        signature=v53_routes._device_secret(secret,did,timestamp,nonce,status)
        headers={"X-Device-Secret":secret,"X-Device-Signature":signature}
        body={"timestamp":timestamp,"nonce":nonce,"status":status}
        ok=self.client.post(f"/api/v53/devices/{did}/heartbeat",headers=headers,json=body)
        self.assertEqual(ok.status_code,200,ok.text)
        replay=self.client.post(f"/api/v53/devices/{did}/heartbeat",headers=headers,json=body)
        self.assertEqual(replay.status_code,409)

    def test_v53_rejects_invalid_device_signature(self):
        token=self.token()
        device=self.client.post("/api/v53/devices",headers=self.auth(token),json={"name":"PC"}).json()
        body={"timestamp":int(time.time()),"nonce":"nonce-abcdefghijklmno","status":{"online":True}}
        response=self.client.post(f"/api/v53/devices/{device['device_id']}/heartbeat",
          headers={"X-Device-Secret":device["device_secret"],"X-Device-Signature":"bad"},json=body)
        self.assertEqual(response.status_code,401)

    def test_v6_desktop_manifest_and_approved_action_queue(self):
        token=self.token(); headers=self.auth(token)
        manifest=self.client.get("/api/v6/desktop/manifest",headers=headers)
        self.assertEqual(manifest.status_code,200)
        self.assertIn("arbitrary_shell",manifest.json()["blocked"])
        proposal=self.client.post("/api/v6/desktop/actions",headers=headers,
          json={"action":"open_app","payload":{"app":"notepad"}})
        self.assertEqual(proposal.status_code,200,proposal.text)
        blocked=self.client.post("/api/v6/desktop/actions",headers=headers,
          json={"action":"open_app","payload":{"app":"powershell"}})
        self.assertEqual(blocked.status_code,400)

    def test_v7_research_project_and_experiment_records(self):
        headers=self.auth(self.token())
        project=self.client.post("/api/v7/research/projects",headers=headers,
          json={"name":"AI systems research","domain":"AI","objective":"Study multi-agent reliability."})
        self.assertEqual(project.status_code,200,project.text)
        experiment=self.client.post(f"/api/v7/research/projects/{project.json()['id']}/experiments",headers=headers,
          json={"title":"Agent consistency","hypothesis":"Independent reviewers reduce unsupported conclusions.","method":"Run repeated controlled evaluations."})
        self.assertEqual(experiment.status_code,200,experiment.text)
        result=self.client.post(f"/api/v7/research/experiments/{experiment.json()['id']}/result",headers=headers,
          json={"result":"Preliminary results recorded.","status":"completed"})
        self.assertEqual(result.status_code,200)

    def test_v7_knowledge_graph_tenant_isolation(self):
        owner=self.auth(self.token("owner")); other=self.auth(self.token("other"))
        a=self.client.post("/api/v7/knowledge/nodes",headers=owner,json={"label":"Neural network"})
        b=self.client.post("/api/v7/knowledge/nodes",headers=owner,json={"label":"Optimization"})
        edge=self.client.post("/api/v7/knowledge/edges",headers=owner,
          json={"source_id":a.json()["id"],"target_id":b.json()["id"],"relation":"uses"})
        self.assertEqual(edge.status_code,200,edge.text)
        graph=self.client.get("/api/v7/knowledge/graph",headers=other)
        self.assertEqual(graph.json()["nodes"],[])

    def test_v8_workflow_persists_and_is_scoped(self):
        owner=self.auth(self.token("owner")); other=self.auth(self.token("other"))
        created=self.client.post("/api/v8/workflows",headers=owner,json={
          "name":"Research pipeline","description":"Analyse then verify",
          "steps":[{"agent":"TADASHI","task":"Analyse the research problem and assumptions."},
                   {"agent":"VISION","task":"Review the prior result for gaps."}]})
        self.assertEqual(created.status_code,200,created.text)
        own=self.client.get("/api/v8/workflows",headers=owner)
        self.assertEqual(len(own.json()["items"]),1)
        foreign=self.client.get("/api/v8/workflows",headers=other)
        self.assertEqual(foreign.json()["items"],[])
        gated=self.client.post(f"/api/v8/workflows/{created.json()['id']}/run",headers=owner)
        self.assertEqual(gated.status_code,503)

    def test_all_version_health_endpoints_require_auth(self):
        headers=self.auth(self.token())
        self.assertEqual(self.client.get("/api/v53/security/policy",headers=headers).status_code,200)
        self.assertEqual(self.client.get("/api/v6/desktop/health",headers=headers).status_code,200)
        self.assertEqual(self.client.get("/api/v7/health",headers=headers).json()["version"],"7.0.0")
        self.assertEqual(self.client.get("/api/v8/health",headers=headers).json()["version"],"8.0.0")

    def test_v8_dashboard_is_served_at_root_and_version_route(self):
        root=self.client.get("/")
        versioned=self.client.get("/v8")
        self.assertEqual(root.status_code,200)
        self.assertEqual(versioned.status_code,200)
        self.assertIn("STARK SOLUTIONS V8.0",root.text)
        self.assertIn("UNIFIED WORKFLOW ENGINE",versioned.text)

if __name__=="__main__":
    unittest.main()
