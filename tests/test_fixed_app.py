"""Automated checks for the hardened demo. Run: python -m unittest discover -s tests -v"""
import os
import tempfile
import unittest

from fixed import app as fixed_app
from fixed.init_db import initialize_database


class LoginSecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")
        initialize_database(self.db_path)
        fixed_app.DATABASE = self.db_path
        fixed_app.failed_attempts.clear()
        self.client = fixed_app.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_login_succeeds(self):
        response = self.client.post("/login", data={"username": "admin", "password": "password"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Welcome", response.data)

    def test_invalid_login_fails(self):
        response = self.client.post("/login", data={"username": "admin", "password": "wrong"})
        self.assertEqual(response.status_code, 401)

    def test_sql_injection_string_does_not_bypass_login(self):
        response = self.client.post("/login", data={"username": "' OR 1=1 -- ", "password": "anything"})
        self.assertEqual(response.status_code, 401)

    def test_sixth_failed_attempt_is_rate_limited(self):
        for _ in range(5):
            response = self.client.post("/login", data={"username": "admin", "password": "wrong"})
            self.assertEqual(response.status_code, 401)
        response = self.client.post("/login", data={"username": "admin", "password": "wrong"})
        self.assertEqual(response.status_code, 429)


if __name__ == "__main__":
    unittest.main()
