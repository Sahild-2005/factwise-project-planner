import json
from uuid import uuid4

from django.test import TestCase
from django.utils import timezone

from team_base import TeamBase

from factwise_planner.models import (
    User,
    Team,
    TeamMembership,
    ProjectBoard,
    Task
)

from factwise_planner.services.team_service import (
    TeamService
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


class TeamServiceTests(TestCase):

    def setUp(self):

        self.service = TeamService()
        self.user_service = UserService()

        self.admin_id = self.create_user("admin_user")
        self.member_id = self.create_user("member_user")

    def create_user(self, name):

        response = self.user_service.create_user(
            json.dumps({
                "name": name,
                "display_name": name
            })
        )

        return json.loads(response)["id"]

    def create_team(self, name="Development Team"):

        response = self.service.create_team(
            json.dumps({
                "name": name,
                "description": "Backend development",
                "admin": self.admin_id
            })
        )

        return json.loads(response)["id"]

    def add_members(self, team_id, user_ids):

        return self.service.add_users_to_team(
            json.dumps({
                "id": team_id,
                "users": user_ids
            })
        )

    def remove_members(self, team_id, user_ids):

        return self.service.remove_users_from_team(
            json.dumps({
                "id": team_id,
                "users": user_ids
            })
        )

    def test_base_class_inheritance(self):

        self.assertIsInstance(
            self.service, TeamBase
        )

    def test_create_team(self):

        team_id = self.create_team()

        team = Team.objects.get(pk=team_id)

        self.assertEqual(
            team.name, "Development Team"
        )

        self.assertEqual(
            str(team.admin_id), self.admin_id
        )

    def test_admin_automatically_added(self):

        team_id = self.create_team()

        self.assertTrue(
            TeamMembership.objects.filter(
                team_id=team_id,
                user_id=self.admin_id
            ).exists()
        )

    def test_duplicate_team_name(self):

        self.create_team()

        with self.assertRaises(ConflictError):
            self.create_team()

    def test_team_name_length_exceeded(self):

        with self.assertRaises(ValidationError):
            self.create_team("a" * 65)

    def test_team_name_boundary(self):

        team_id = self.create_team("a" * 64)

        self.assertTrue(
            Team.objects.filter(pk=team_id).exists()
        )

    def test_description_length_exceeded(self):

        with self.assertRaises(ValidationError):

            self.service.create_team(
                json.dumps({
                    "name": "Team",
                    "description": "a" * 129,
                    "admin": self.admin_id
                })
            )

    def test_invalid_admin(self):

        with self.assertRaises(NotFoundError):

            self.service.create_team(
                json.dumps({
                    "name": "Team",
                    "description": "Description",
                    "admin": str(uuid4())
                })
            )

    def test_list_teams_empty(self):

        result = json.loads(
            self.service.list_teams()
        )

        self.assertEqual(result, [])

    def test_list_teams(self):

        self.create_team()

        result = json.loads(
            self.service.list_teams()
        )

        self.assertEqual(len(result), 1)

    def test_describe_team(self):

        team_id = self.create_team()

        result = json.loads(
            self.service.describe_team(
                json.dumps({"id": team_id})
            )
        )

        self.assertEqual(
            result["name"], "Development Team"
        )

    def test_describe_nonexistent_team(self):

        with self.assertRaises(NotFoundError):

            self.service.describe_team(
                json.dumps({
                    "id": str(uuid4())
                })
            )

    def test_update_team(self):

        team_id = self.create_team()

        self.service.update_team(
            json.dumps({
                "id": team_id,
                "team": {
                    "name": "Updated Team",
                    "description": "Updated description",
                    "admin": self.admin_id
                }
            })
        )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(
            team.name, "Updated Team"
        )

    def test_update_team_same_name(self):

        team_id = self.create_team()

        response = self.service.update_team(
            json.dumps({
                "id": team_id,
                "team": {
                    "name": "Development Team",
                    "description": "New description",
                    "admin": self.admin_id
                }
            })
        )

        self.assertEqual(json.loads(response), {})

    def test_update_duplicate_team_name(self):

        team_id = self.create_team("Team One")

        self.create_team("Team Two")

        with self.assertRaises(ConflictError):

            self.service.update_team(
                json.dumps({
                    "id": team_id,
                    "team": {
                        "name": "Team Two",
                        "description": "Description",
                        "admin": self.admin_id
                    }
                })
            )

    def test_update_team_admin(self):

        team_id = self.create_team()

        self.service.update_team(
            json.dumps({
                "id": team_id,
                "team": {
                    "name": "Development Team",
                    "description": "Description",
                    "admin": self.member_id
                }
            })
        )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(
            str(team.admin_id), self.member_id
        )

        self.assertTrue(
            team.members.filter(
                pk=self.member_id
            ).exists()
        )

    def test_add_users(self):

        team_id = self.create_team()

        self.add_members(
            team_id, [self.member_id]
        )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(team.members.count(), 2)

    def test_duplicate_membership_prevention(self):

        team_id = self.create_team()

        self.add_members(
            team_id, [self.member_id]
        )

        self.add_members(
            team_id, [self.member_id]
        )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(team.members.count(), 2)

    def test_add_nonexistent_user(self):

        team_id = self.create_team()

        with self.assertRaises(NotFoundError):

            self.add_members(
                team_id, [str(uuid4())]
            )

    def test_add_users_request_limit(self):

        team_id = self.create_team()

        user_ids = [
            str(uuid4()) for _ in range(51)
        ]

        with self.assertRaises(ValidationError):

            self.add_members(team_id, user_ids)

    def test_team_capacity(self):

        team_id = self.create_team()

        users = [
            User(
                name=f"capacity_user_{i}",
                display_name=f"User {i}"
            )
            for i in range(49)
        ]

        User.objects.bulk_create(users)

        self.add_members(
            team_id,
            [str(user.id) for user in users]
        )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(team.members.count(), 50)

        with self.assertRaises(BusinessRuleError):

            self.add_members(
                team_id, [self.member_id]
            )

    def test_add_users_atomicity(self):

        team_id = self.create_team()

        with self.assertRaises(NotFoundError):

            self.add_members(
                team_id,
                [self.member_id, str(uuid4())]
            )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(team.members.count(), 1)

    def test_remove_users(self):

        team_id = self.create_team()

        self.add_members(
            team_id, [self.member_id]
        )

        self.remove_members(
            team_id, [self.member_id]
        )

        team = Team.objects.get(pk=team_id)

        self.assertEqual(team.members.count(), 1)

    def test_remove_admin(self):

        team_id = self.create_team()

        with self.assertRaises(BusinessRuleError):

            self.remove_members(
                team_id, [self.admin_id]
            )

    def test_remove_nonmember(self):

        team_id = self.create_team()

        with self.assertRaises(BusinessRuleError):

            self.remove_members(
                team_id, [self.member_id]
            )

    def test_remove_users_request_limit(self):

        team_id = self.create_team()

        user_ids = [
            str(uuid4()) for _ in range(51)
        ]

        with self.assertRaises(ValidationError):

            self.remove_members(team_id, user_ids)

    def test_remove_user_with_incomplete_task(self):

        team_id = self.create_team()

        self.add_members(
            team_id, [self.member_id]
        )

        board = ProjectBoard.objects.create(
            name="Sprint 1",
            description="Testing",
            team_id=team_id,
            creation_time=timezone.now()
        )

        Task.objects.create(
            title="Pending Task",
            description="Testing",
            board=board,
            user_id=self.member_id,
            creation_time=timezone.now()
        )

        with self.assertRaises(BusinessRuleError):

            self.remove_members(
                team_id, [self.member_id]
            )

    def test_list_team_users(self):

        team_id = self.create_team()

        self.add_members(
            team_id, [self.member_id]
        )

        result = json.loads(
            self.service.list_team_users(
                json.dumps({"id": team_id})
            )
        )

        self.assertEqual(len(result), 2)

        returned_ids = {
            user["id"] for user in result
        }

        self.assertIn(self.admin_id, returned_ids)
        self.assertIn(self.member_id, returned_ids)

    def test_user_team_integration(self):

        team_id = self.create_team()

        self.add_members(
            team_id, [self.member_id]
        )

        result = json.loads(
            self.user_service.get_user_teams(
                json.dumps({
                    "id": self.member_id
                })
            )
        )

        self.assertEqual(len(result), 1)

        self.assertEqual(
            result[0]["name"],
            "Development Team"
        )