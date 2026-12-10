import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities_patch = patch.dict(
            activities,
            {"Chess Club": {"participants": ["student@example.com", "other@example.com"]}},
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_requested_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "student@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])

    def test_unknown_activity_returns_not_found(self):
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unknown_participant_returns_not_found_without_changes(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["student@example.com", "other@example.com"],
        )


if __name__ == "__main__":
    unittest.main()
