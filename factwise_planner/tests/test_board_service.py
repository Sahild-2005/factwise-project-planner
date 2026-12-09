import json

from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from django.test import TestCase, override_settings
from django.utils import timezone

from project_board_base import ProjectBoardBase

from factwise_planner.models import (
    ProjectBoard,
    Task
)

from factwise_planner.services.user_service import UserService
from factwise_planner.services.team_service import TeamService
from factwise_planner.services.board_service import BoardService

from factwise_planner.exceptions import (
    ValidationError,
    ConflictError,
    NotFoundError,
    BusinessRuleError
)


class BoardServiceTests(TestCase):

    def setUp(self):

        self.service = BoardService()
        self.user_service = UserService()
        self.team_service = TeamService()

        self.admin_id = self.create_user("admin")
        self.member_id = self.create_user("member")
        self.outsider_id = self.create_user("outsider")

        self.team_id = self.create_team("Development Team")

        self.team_service.add_users_to_team(
            json.dumps({
                "id": self.team_id,
                "users": [self.member_id]
            })
        )

    def create_user(self, name):

        return json.loads(
            self.user_service.create_user(
                json.dumps({
                    "name": name,
                    "display_name": name
                })
            )
        )["id"]

    def create_team(self, name):

        return json.loads(
            self.team_service.create_team(
                json.dumps({
                    "name": name,
                    "description": "Test team",
                    "admin": self.admin_id
                })
            )
        )["id"]

    def create_board(
        self,
        name="Sprint 1",
        team_id=None,
        **overrides
    ):

        data = {
            "name": name,
            "description": "Test board",
            "team_id": team_id or self.team_id,
            "creation_time": timezone.now().isoformat()
        }

        data.update(overrides)

        return json.loads(
            self.service.create_board(
                json.dumps(data)
            )
        )["id"]

    def create_task(
        self,
        board_id,
        title="Implement API",
        user_id=None,
        **overrides
    ):

        data = {
            "board_id": board_id,
            "title": title,
            "description": "Test task",
            "user_id": user_id or self.member_id,
            "creation_time": timezone.now().isoformat()
        }

        data.update(overrides)

        return json.loads(
            self.service.add_task(
                json.dumps(data)
            )
        )["id"]

    def close_board(self, board_id):

        return self.service.close_board(
            json.dumps({"id": board_id})
        )

    def update_status(self, task_id, status):

        return self.service.update_task_status(
            json.dumps({
                "id": task_id,
                "status": status
            })
        )

    def test_base_class_inheritance(self):

        self.assertIsInstance(
            self.service, ProjectBoardBase
        )

    def test_create_board(self):

        board_id = self.create_board()

        board = ProjectBoard.objects.get(pk=board_id)

        self.assertEqual(board.name, "Sprint 1")
        self.assertEqual(board.status, "OPEN")
        self.assertIsNone(board.end_time)

    def test_duplicate_board_name(self):

        self.create_board()

        with self.assertRaises(ConflictError):
            self.create_board()

    def test_same_board_name_different_teams(self):

        self.create_board()

        other_team_id = self.create_team("Testing Team")

        board_id = self.create_board(
            team_id=other_team_id
        )

        self.assertTrue(
            ProjectBoard.objects.filter(
                pk=board_id
            ).exists()
        )

    def test_board_name_boundary(self):

        board_id = self.create_board("a" * 64)

        self.assertTrue(
            ProjectBoard.objects.filter(
                pk=board_id
            ).exists()
        )

    def test_board_name_length_exceeded(self):

        with self.assertRaises(ValidationError):
            self.create_board("a" * 65)

    def test_board_description_length_exceeded(self):

        with self.assertRaises(ValidationError):
            self.create_board(description="a" * 129)

    def test_create_board_invalid_team(self):

        with self.assertRaises(NotFoundError):
            self.create_board(team_id=str(uuid4()))

    def test_invalid_board_creation_time(self):

        with self.assertRaises(ValidationError):
            self.create_board(
                creation_time="invalid-date"
            )

    def test_add_task(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        task = Task.objects.get(pk=task_id)

        self.assertEqual(task.title, "Implement API")
        self.assertEqual(task.status, "OPEN")
        self.assertEqual(
            str(task.user_id), self.member_id
        )

    def test_duplicate_task_title(self):

        board_id = self.create_board()

        self.create_task(board_id)

        with self.assertRaises(ConflictError):
            self.create_task(board_id)

    def test_same_task_title_different_boards(self):

        board_one = self.create_board("Sprint 1")
        board_two = self.create_board("Sprint 2")

        self.create_task(board_one)
        self.create_task(board_two)

        self.assertEqual(Task.objects.count(), 2)

    def test_task_title_boundary(self):

        board_id = self.create_board()

        task_id = self.create_task(
            board_id, title="a" * 64
        )

        self.assertTrue(
            Task.objects.filter(pk=task_id).exists()
        )

    def test_task_title_length_exceeded(self):

        board_id = self.create_board()

        with self.assertRaises(ValidationError):
            self.create_task(
                board_id, title="a" * 65
            )

    def test_task_description_length_exceeded(self):

        board_id = self.create_board()

        with self.assertRaises(ValidationError):
            self.create_task(
                board_id,
                description="a" * 129
            )

    def test_assign_task_to_nonmember(self):

        board_id = self.create_board()

        with self.assertRaises(BusinessRuleError):
            self.create_task(
                board_id,
                user_id=self.outsider_id
            )

    def test_assign_task_to_nonexistent_user(self):

        board_id = self.create_board()

        with self.assertRaises(NotFoundError):
            self.create_task(
                board_id,
                user_id=str(uuid4())
            )

    def test_add_task_nonexistent_board(self):

        with self.assertRaises(NotFoundError):
            self.create_task(str(uuid4()))

    def test_add_task_missing_board_id(self):

        with self.assertRaises(ValidationError):

            self.service.add_task(
                json.dumps({
                    "title": "Test Task",
                    "description": "Testing",
                    "user_id": self.member_id,
                    "creation_time": timezone.now().isoformat()
                })
            )

    def test_add_task_to_closed_board(self):

        board_id = self.create_board()

        self.close_board(board_id)

        with self.assertRaises(BusinessRuleError):
            self.create_task(board_id)

    def test_update_task_in_progress(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        self.update_status(
            task_id, "IN_PROGRESS"
        )

        task = Task.objects.get(pk=task_id)

        self.assertEqual(task.status, "IN_PROGRESS")

    def test_update_task_complete(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        self.update_status(
            task_id, "COMPLETE"
        )

        task = Task.objects.get(pk=task_id)

        self.assertEqual(task.status, "COMPLETE")

    def test_invalid_task_status(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        with self.assertRaises(ValidationError):
            self.update_status(
                task_id, "FINISHED"
            )

    def test_update_nonexistent_task(self):

        with self.assertRaises(NotFoundError):
            self.update_status(
                str(uuid4()), "COMPLETE"
            )

    def test_close_board_with_incomplete_tasks(self):

        board_id = self.create_board()

        self.create_task(board_id)

        with self.assertRaises(BusinessRuleError):
            self.close_board(board_id)

        board = ProjectBoard.objects.get(pk=board_id)

        self.assertEqual(board.status, "OPEN")
        self.assertIsNone(board.end_time)

    def test_close_board_all_tasks_complete(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        self.update_status(
            task_id, "COMPLETE"
        )

        self.close_board(board_id)

        board = ProjectBoard.objects.get(pk=board_id)

        self.assertEqual(board.status, "CLOSED")
        self.assertIsNotNone(board.end_time)

    def test_close_empty_board(self):

        board_id = self.create_board()

        self.close_board(board_id)

        board = ProjectBoard.objects.get(pk=board_id)

        self.assertEqual(board.status, "CLOSED")

    def test_close_already_closed_board(self):

        board_id = self.create_board()

        self.close_board(board_id)

        with self.assertRaises(BusinessRuleError):
            self.close_board(board_id)

    def test_update_task_on_closed_board(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        self.update_status(
            task_id, "COMPLETE"
        )

        self.close_board(board_id)

        with self.assertRaises(BusinessRuleError):
            self.update_status(
                task_id, "OPEN"
            )

    def test_removed_member_task_cannot_reopen(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        self.update_status(task_id, "COMPLETE")

        self.team_service.remove_users_from_team(
            json.dumps({
                "id": self.team_id,
                "users": [self.member_id]
            })
        )

        with self.assertRaises(BusinessRuleError):
            self.update_status(task_id, "OPEN")

    def test_list_open_boards(self):

        open_board = self.create_board("Open Board")

        closed_board = self.create_board("Closed Board")

        self.close_board(closed_board)

        result = json.loads(
            self.service.list_boards(
                json.dumps({
                    "id": self.team_id
                })
            )
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], open_board)

    def test_list_boards_empty(self):

        result = json.loads(
            self.service.list_boards(
                json.dumps({
                    "id": self.team_id
                })
            )
        )

        self.assertEqual(result, [])

    def test_list_boards_team_isolation(self):

        self.create_board()

        other_team_id = self.create_team("Other Team")

        result = json.loads(
            self.service.list_boards(
                json.dumps({
                    "id": other_team_id
                })
            )
        )

        self.assertEqual(result, [])

    def test_export_board(self):

        board_id = self.create_board()

        task_id = self.create_task(board_id)

        self.update_status(
            task_id, "COMPLETE"
        )

        with TemporaryDirectory() as directory:

            with override_settings(
                BASE_DIR=Path(directory)
            ):

                result = json.loads(
                    self.service.export_board(
                        json.dumps({
                            "id": board_id
                        })
                    )
                )

                file_path = (
                    Path(directory)
                    / "out"
                    / result["out_file"]
                )

                self.assertTrue(file_path.exists())

                content = file_path.read_text(
                    encoding="utf-8"
                )

                self.assertIn("Sprint 1", content)
                self.assertIn("Implement API", content)
                self.assertIn("COMPLETE", content)
                self.assertIn("100.0%", content)

    def test_export_empty_board(self):

        board_id = self.create_board()

        with TemporaryDirectory() as directory:

            with override_settings(
                BASE_DIR=Path(directory)
            ):

                result = json.loads(
                    self.service.export_board(
                        json.dumps({
                            "id": board_id
                        })
                    )
                )

                file_path = (
                    Path(directory)
                    / "out"
                    / result["out_file"]
                )

                content = file_path.read_text(
                    encoding="utf-8"
                )

                self.assertIn(
                    "No tasks available.", content
                )

    def test_export_nonexistent_board(self):

        with self.assertRaises(NotFoundError):

            self.service.export_board(
                json.dumps({
                    "id": str(uuid4())
                })
            )