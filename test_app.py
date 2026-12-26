import unittest
from app import get_response


class TestOpsPulse(unittest.TestCase):

    def test_homepage(self):
        status, data = get_response("/")
        self.assertEqual(status, 200)
        self.assertEqual(data["application"], "OpsPulse")

    def test_health(self):
        status, data = get_response("/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "healthy")

    def test_readiness(self):
        status, data = get_response("/readyz")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ready")

    def test_incidents(self):
        status, data = get_response("/api/incidents")
        self.assertEqual(status, 200)
        self.assertEqual(len(data["incidents"]), 3)

    def test_summary(self):
        status, data = get_response("/api/summary")
        self.assertEqual(status, 200)
        self.assertEqual(data["total_incidents"], 3)
        self.assertEqual(data["open_incidents"], 1)
        self.assertEqual(data["resolved_incidents"], 2)

    def test_invalid_endpoint(self):
        status, data = get_response("/does-not-exist")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()