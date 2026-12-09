from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from factwise_planner.models import (
    User,
    Team,
    TeamMembership,
    ProjectBoard,
    Task
)


class ModelConstraintTests(TestCase):

    def setUp(self):

        self.user = User.objects.create(
            name="test_user",
            display_name="Test User"
        )

        self.team = Team.objects.create(
            name="Test Team",
            description="Testing constraints",
            admin=self.user
        )

        self.board = ProjectBoard.objects.create(
            name="Sprint 1",
            description="Testing",
            team=self.team,
            creation_time=timezone.now()
        )

    def test_unique_username(self):

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                User.objects.create(
                    name="test_user",
                    display_name="Duplicate User"
                )

    def test_unique_team_name(self):

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                Team.objects.create(
                    name="Test Team",
                    description="Duplicate team",
                    admin=self.user
                )

    def test_unique_team_membership(self):

        TeamMembership.objects.create(
            team=self.team,
            user=self.user
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                TeamMembership.objects.create(
                    team=self.team,
                    user=self.user
                )

    def test_unique_board_name_per_team(self):

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                ProjectBoard.objects.create(
                    name="Sprint 1",
                    description="Duplicate board",
                    team=self.team,
                    creation_time=timezone.now()
                )

    def test_unique_task_title_per_board(self):

        Task.objects.create(
            title="Test Task",
            description="Testing",
            board=self.board,
            user=self.user,
            creation_time=timezone.now()
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                Task.objects.create(
                    title="Test Task",
                    description="Duplicate task",
                    board=self.board,
                    user=self.user,
                    creation_time=timezone.now()
                )

    def test_invalid_board_status(self):

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                ProjectBoard.objects.filter(
                    pk=self.board.pk
                ).update(status="INVALID")

    def test_invalid_task_status(self):

        task = Task.objects.create(
            title="Test Task",
            description="Testing",
            board=self.board,
            user=self.user,
            creation_time=timezone.now()
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():

                Task.objects.filter(
                    pk=task.pk
                ).update(status="INVALID")