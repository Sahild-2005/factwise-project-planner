import json
from uuid import uuid4

from django.test import TestCase

from user_base import UserBase

from factwise_planner.models import (
    User,
    Team,
    TeamMembership
)

from factwise_planner.services.user_service import (
    UserService
)

from factwise_planner.exceptions import (
    ValidationError,
    ConflictError,
    NotFoundError,
    BusinessRuleError
)


class UserServiceTests(TestCase):

    def setUp(self):
        self.service = UserService()

    def create_sample_user(self):
        response = self.service.create_user(
            json.dumps({
                "name": "sahil",
                "display_name": "Sahil Dhumal"
            })
        )

        return json.loads(response)["id"]

    def test_base_class_inheritance(self):
        self.assertIsInstance(
            self.service, UserBase
        )

    def test_create_user(self):
        user_id = self.create_sample_user()

        user = User.objects.get(pk=user_id)

        self.assertEqual(user.name, "sahil")
        self.assertEqual(
            user.display_name, "Sahil Dhumal"
        )

    def test_duplicate_username(self):
        self.create_sample_user()

        with self.assertRaises(ConflictError):
            self.create_sample_user()

    def test_username_length_exceeded(self):
        with self.assertRaises(ValidationError):
            self.service.create_user(
                json.dumps({
                    "name": "a" * 65,
                    "display_name": "Test User"
                })
            )

    def test_display_name_length_exceeded(self):
        with self.assertRaises(ValidationError):
            self.service.create_user(
                json.dumps({
                    "name": "test",
                    "display_name": "a" * 65
                })
            )

    def test_create_user_boundary(self):
        response = self.service.create_user(
            json.dumps({
                "name": "a" * 64,
                "display_name": "b" * 64
            })
        )

        self.assertIn("id", json.loads(response))

    def test_missing_required_field(self):
        with self.assertRaises(ValidationError):
            self.service.create_user(
                json.dumps({
                    "name": "sahil"
                })
            )

    def test_empty_username(self):
        with self.assertRaises(ValidationError):
            self.service.create_user(
                json.dumps({
                    "name": "",
                    "display_name": "Test User"
                })
            )

    def test_invalid_json(self):
        with self.assertRaises(ValidationError):
            self.service.create_user(
                '{"name": }'
            )

    def test_list_users_empty(self):
        response = self.service.list_users()

        self.assertEqual(json.loads(response), [])

    def test_list_users(self):
        self.create_sample_user()

        users = json.loads(
            self.service.list_users()
        )

        self.assertEqual(len(users), 1)
        self.assertEqual(users[0]["name"], "sahil")

    def test_describe_user(self):
        user_id = self.create_sample_user()

        response = self.service.describe_user(
            json.dumps({"id": user_id})
        )

        user = json.loads(response)

        self.assertEqual(user["name"], "sahil")

        self.assertEqual(
            user["description"],
            "Sahil Dhumal"
        )

        self.assertEqual(
            set(user.keys()),
            {"name", "description", "creation_time"}
        )

    def test_describe_nonexistent_user(self):
        with self.assertRaises(NotFoundError):
            self.service.describe_user(
                json.dumps({
                    "id": str(uuid4())
                })
            )

    def test_invalid_user_id(self):
        with self.assertRaises(ValidationError):
            self.service.describe_user(
                json.dumps({
                    "id": "invalid-id"
                })
            )

    def test_update_user(self):
        user_id = self.create_sample_user()

        response = self.service.update_user(
            json.dumps({
                "id": user_id,
                "user": {
                    "name": "sahil",
                    "display_name": "Updated Name"
                }
            })
        )

        user = User.objects.get(pk=user_id)

        self.assertEqual(
            user.display_name, "Updated Name"
        )

        self.assertEqual(json.loads(response), {})

    def test_username_cannot_be_changed(self):
        user_id = self.create_sample_user()

        with self.assertRaises(BusinessRuleError):
            self.service.update_user(
                json.dumps({
                    "id": user_id,
                    "user": {
                        "name": "new_username",
                        "display_name": "Updated Name"
                    }
                })
            )

        user = User.objects.get(pk=user_id)

        self.assertEqual(user.name, "sahil")

    def test_update_display_name_boundary(self):
        user_id = self.create_sample_user()

        self.service.update_user(
            json.dumps({
                "id": user_id,
                "user": {
                    "name": "sahil",
                    "display_name": "a" * 128
                }
            })
        )

        user = User.objects.get(pk=user_id)

        self.assertEqual(len(user.display_name), 128)

    def test_update_display_name_exceeded(self):
        user_id = self.create_sample_user()

        with self.assertRaises(ValidationError):
            self.service.update_user(
                json.dumps({
                    "id": user_id,
                    "user": {
                        "name": "sahil",
                        "display_name": "a" * 129
                    }
                })
            )

    def test_update_nonexistent_user(self):
        with self.assertRaises(NotFoundError):
            self.service.update_user(
                json.dumps({
                    "id": str(uuid4()),
                    "user": {
                        "name": "unknown",
                        "display_name": "Unknown User"
                    }
                })
            )

    def test_get_user_teams_empty(self):
        user_id = self.create_sample_user()

        response = self.service.get_user_teams(
            json.dumps({"id": user_id})
        )

        self.assertEqual(json.loads(response), [])

    def test_get_user_teams(self):
        user_id = self.create_sample_user()

        user = User.objects.get(pk=user_id)

        team = Team.objects.create(
            name="Development Team",
            description="Backend development",
            admin=user
        )

        TeamMembership.objects.create(
            team=team,
            user=user
        )

        response = self.service.get_user_teams(
            json.dumps({"id": user_id})
        )

        teams = json.loads(response)

        self.assertEqual(len(teams), 1)

        self.assertEqual(
            teams[0]["name"],
            "Development Team"
        )

    def test_get_teams_nonexistent_user(self):
        with self.assertRaises(NotFoundError):
            self.service.get_user_teams(
                json.dumps({
                    "id": str(uuid4())
                })
            )