import os
import tempfile
import unittest
from fastapi.testclient import TestClient
import app as stark

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False)
        self.tmp.close()
        stark.DB = self.tmp.name
        stark.KEY = ""
        stark.init_db()
        self.client = TestClient(stark.app)

    def tearDown(self):
        self.client.close()
        os.unlink(self.tmp.name)

    def test_health_does_not_expose_secret(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["genrank_key_configured"])
        self.assertNotIn("GENRANK_API_KEY", response.text)

    def test_rejects_unsupported_language(self):
        response = self.client.get("/api/categories?language=xx")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"]["code"], "INVALID_LANGUAGE")

    def test_missing_key_is_explicit_not_fake_data(self):
        response = self.client.get("/api/search?q=Samsung&language=ko")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"]["code"], "GENRANK_KEY_MISSING")

    def test_rejects_invalid_entity_identifier(self):
        response = self.client.get("/api/entity/../../secrets/overview?language=ko")
        self.assertIn(response.status_code, (400, 404))

if __name__ == "__main__":
    unittest.main()
