import json

from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone


class ApiTests(TestCase):

    def post(self, endpoint, data):

        return self.client.post(
            reverse(endpoint),
            data=json.dumps(data),
            content_type="application/json"
        )

    def create_user(self, name="test_user"):

        response = self.post(
            "create_user",
            {
                "name": name,
                "display_name": name
            }
        )

        self.assertEqual(response.status_code, 201)

        return response.json()["id"]

    def test_health_check(self):

        response = self.client.get(
            reverse("health_check")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_create_user(self):

        response = self.post(
            "create_user",
            {
                "name": "sahil",
                "display_name": "Sahil"
            }
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("id", response.json())

    def test_list_users(self):

        self.create_user()

        response = self.client.get(
            reverse("list_users")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_duplicate_user_conflict(self):

        self.create_user()

        response = self.post(
            "create_user",
            {
                "name": "test_user",
                "display_name": "Duplicate"
            }
        )

        self.assertEqual(response.status_code, 409)

        self.assertEqual(
            response.json()["error"]["type"],
            "ConflictError"
        )

    def test_missing_required_field(self):

        response = self.post(
            "create_user",
            {"name": "test"}
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_json(self):

        response = self.client.post(
            reverse("create_user"),
            data='{"name": }',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_user_not_found(self):

        response = self.post(
            "describe_user",
            {"id": str(uuid4())}
        )

        self.assertEqual(response.status_code, 404)

    def test_method_not_allowed(self):

        response = self.client.get(
            reverse("create_user")
        )

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response["Allow"], "POST")

    def test_unsupported_media_type(self):

        response = self.client.post(
            reverse("create_user"),
            data="test",
            content_type="text/plain"
        )

        self.assertEqual(response.status_code, 415)

    def test_invalid_utf8(self):

        response = self.client.post(
            reverse("create_user"),
            data=b"\xff",
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)

    def test_update_user(self):

        user_id = self.create_user()

        response = self.post(
            "update_user",
            {
                "id": user_id,
                "user": {
                    "name": "test_user",
                    "display_name": "Updated Name"
                }
            }
        )

        self.assertEqual(response.status_code, 200)

        response = self.post(
            "describe_user",
            {"id": user_id}
        )

        self.assertEqual(
            response.json()["description"],
            "Updated Name"
        )

    def test_complete_project_workflow(self):

        admin_id = self.create_user("admin")
        member_id = self.create_user("member")

        # Create team

        response = self.post(
            "create_team",
            {
                "name": "Development Team",
                "description": "Integration testing",
                "admin": admin_id
            }
        )

        self.assertEqual(response.status_code, 201)

        team_id = response.json()["id"]

        # Add member

        response = self.post(
            "add_users_to_team",
            {
                "id": team_id,
                "users": [member_id]
            }
        )

        self.assertEqual(response.status_code, 200)

        # Verify membership

        response = self.post(
            "list_team_users",
            {"id": team_id}
        )

        self.assertEqual(len(response.json()), 2)

        # Create board

        response = self.post(
            "create_board",
            {
                "name": "Sprint 1",
                "description": "Testing board",
                "team_id": team_id,
                "creation_time": timezone.now().isoformat()
            }
        )

        self.assertEqual(response.status_code, 201)

        board_id = response.json()["id"]

        # Create task

        response = self.post(
            "add_task",
            {
                "board_id": board_id,
                "title": "Implement API",
                "description": "Testing task",
                "user_id": member_id,
                "creation_time": timezone.now().isoformat()
            }
        )

        self.assertEqual(response.status_code, 201)

        task_id = response.json()["id"]

        # Reject premature closure

        response = self.post(
            "close_board",
            {"id": board_id}
        )

        self.assertEqual(response.status_code, 400)

        # Complete task

        response = self.post(
            "update_task_status",
            {
                "id": task_id,
                "status": "COMPLETE"
            }
        )

        self.assertEqual(response.status_code, 200)

        # Close board

        response = self.post(
            "close_board",
            {"id": board_id}
        )

        self.assertEqual(response.status_code, 200)

        # Verify open boards

        response = self.post(
            "list_boards",
            {"id": team_id}
        )

        self.assertEqual(response.json(), [])

        # Export board

        with TemporaryDirectory() as directory:

            with override_settings(
                BASE_DIR=Path(directory)
            ):

                response = self.post(
                    "export_board",
                    {"id": board_id}
                )

                self.assertEqual(
                    response.status_code, 200
                )

                file_path = (
                    Path(directory)
                    / "out"
                    / response.json()["out_file"]
                )

                self.assertTrue(file_path.exists())

                content = file_path.read_text(
                    encoding="utf-8"
                )

                self.assertIn("100.0%", content)
                self.assertIn("CLOSED", content)