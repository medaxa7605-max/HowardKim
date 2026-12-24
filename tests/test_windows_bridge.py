import unittest
from windows_bridge import validate_command, validate_public_https_url

class WindowsBridgeValidationTests(unittest.TestCase):
    def test_accepts_public_https_url(self):
        self.assertEqual(validate_public_https_url("https://example.com/docs"),"https://example.com/docs")

    def test_rejects_http_url(self):
        with self.assertRaises(ValueError):
            validate_public_https_url("http://example.com")

    def test_rejects_loopback_and_private_ip(self):
        for url in ("https://localhost","https://127.0.0.1","https://192.168.1.10","https://router.local"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate_public_https_url(url)

    def test_rejects_url_credentials(self):
        with self.assertRaises(ValueError):
            validate_public_https_url("https://user:pass@example.com")

    def test_rejects_unlisted_action(self):
        with self.assertRaises(ValueError):
            validate_command({"action":"run_shell","payload":{"command":"whoami"}})


    def test_accepts_only_allowlisted_windows_apps(self):
        command=validate_command({"action":"open_app","payload":{"app":"notepad"}})
        self.assertEqual(command["payload"]["app"],"notepad")
        with self.assertRaises(ValueError):
            validate_command({"action":"open_app","payload":{"app":"powershell"}})

    def test_accepts_only_allowlisted_windows_apps(self):
        command=validate_command({"action":"open_app","payload":{"app":"notepad"}})
        self.assertEqual(command["payload"]["app"],"notepad")
        with self.assertRaises(ValueError):
            validate_command({"action":"open_app","payload":{"app":"powershell"}})

    def test_accepts_bounded_notification(self):
        command=validate_command({"action":"show_notification","payload":{"title":"STARK","message":"Approved task"}})
        self.assertEqual(command["payload"]["title"],"STARK")

if __name__=="__main__":
    unittest.main()
