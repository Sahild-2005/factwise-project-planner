from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from project_board_base import ProjectBoardBase

from ..models import User, Team, ProjectBoard, Task

from ..exceptions import (
    ConflictError,
    BusinessRuleError,
    PlannerError
)

from ..validators import (
    parse_request,
    require_fields,
    validate_string,
    validate_datetime,
    validate_choice
)

from ..utils import (
    json_response,
    get_object,
    serialize_board
)


class BoardService(ProjectBoardBase):
    """Concrete implementation of board and task APIs."""

    def create_board(self, request: str) -> str:
        """Create a project board for an existing team."""

        data = parse_request(request)

        require_fields(data, [
            "name",
            "description",
            "team_id",
            "creation_time"
        ])

        name = validate_string(
            data["name"], "name", 64
        )

        description = validate_string(
            data["description"],
            "description",
            128,
            allow_empty=True
        )

        team = get_object(
            Team, data["team_id"], "team"
        )

        creation_time = validate_datetime(
            data["creation_time"]
        )

        if ProjectBoard.objects.filter(
            team=team,
            name=name
        ).exists():

            raise ConflictError(
                "Board name already exists for this team."
            )

        try:
            with transaction.atomic():

                board = ProjectBoard.objects.create(
                    name=name,
                    description=description,
                    team=team,
                    creation_time=creation_time,
                    status=ProjectBoard.Status.OPEN
                )

        except IntegrityError as exc:
            raise ConflictError(
                "Unable to create board due to a data conflict."
            ) from exc

        return json_response({
            "id": str(board.id)
        })

    @transaction.atomic
    def close_board(self, request: str) -> str:
        """Close a board when all its tasks are complete."""

        data = parse_request(request)

        require_fields(data, ["id"])

        board = get_object(
            ProjectBoard, data["id"], "board"
        )

        if board.status == ProjectBoard.Status.CLOSED:

            raise BusinessRuleError(
                "Board is already closed."
            )

        has_incomplete_tasks = board.tasks.exclude(
            status=Task.Status.COMPLETE
        ).exists()

        if has_incomplete_tasks:

            raise BusinessRuleError(
                "Cannot close board with incomplete tasks."
            )

        board.status = ProjectBoard.Status.CLOSED
        board.end_time = timezone.now()

        board.save(update_fields=[
            "status",
            "end_time"
        ])

        return json_response({})

    @transaction.atomic
    def add_task(self, request: str) -> str:
        """Create a task on an open board."""

        data = parse_request(request)

        require_fields(data, [
            "board_id",
            "title",
            "description",
            "user_id",
            "creation_time"
        ])

        title = validate_string(
            data["title"], "title", 64
        )

        description = validate_string(
            data["description"],
            "description",
            128,
            allow_empty=True
        )

        board = get_object(
            ProjectBoard,
            data["board_id"],
            "board"
        )

        user = get_object(
            User, data["user_id"], "user"
        )

        creation_time = validate_datetime(
            data["creation_time"]
        )

        if board.status != ProjectBoard.Status.OPEN:

            raise BusinessRuleError(
                "Tasks can only be added to open boards."
            )

        if not board.team.members.filter(
            pk=user.pk
        ).exists():

            raise BusinessRuleError(
                "Assigned user must be a member of the team."
            )

        if Task.objects.filter(
            board=board,
            title=title
        ).exists():

            raise ConflictError(
                "Task title already exists on this board."
            )

        try:
            with transaction.atomic():

                task = Task.objects.create(
                    title=title,
                    description=description,
                    board=board,
                    user=user,
                    creation_time=creation_time,
                    status=Task.Status.OPEN
                )

        except IntegrityError as exc:
            raise ConflictError(
                "Unable to create task due to a data conflict."
            ) from exc

        return json_response({
            "id": str(task.id)
        })

    @transaction.atomic
    def update_task_status(self, request: str) -> str:
        """Update the status of an existing task."""

        data = parse_request(request)

        require_fields(data, ["id", "status"])

        status = validate_choice(
            data["status"],
            Task.Status.values,
            "status"
        )

        task = get_object(
            Task, data["id"], "task"
        )

        if task.board.status == ProjectBoard.Status.CLOSED:

            raise BusinessRuleError(
                "Tasks on closed boards cannot be modified."
            )

        if status != Task.Status.COMPLETE:

            if not task.board.team.members.filter(
                pk=task.user_id
            ).exists():

                raise BusinessRuleError(
                    "Task assignee is no longer a team member."
                )

        task.status = status

        task.save(update_fields=["status"])

        return json_response({})

    def list_boards(self, request: str) -> str:
        """Return all open boards belonging to a team."""

        data = parse_request(request)

        require_fields(data, ["id"])

        team = get_object(
            Team, data["id"], "team"
        )

        boards = ProjectBoard.objects.filter(
            team=team,
            status=ProjectBoard.Status.OPEN
        ).order_by(
            "creation_time", "id"
        )

        return json_response([
            serialize_board(board)
            for board in boards
        ])

    def export_board(self, request: str) -> str:
        """Export a presentable board report as a TXT file."""

        data = parse_request(request)

        require_fields(data, ["id"])

        board = get_object(
            ProjectBoard, data["id"], "board"
        )

        tasks = list(
            board.tasks.select_related("user").order_by(
                "creation_time", "id"
            )
        )

        total = len(tasks)

        open_count = sum(
            task.status == Task.Status.OPEN
            for task in tasks
        )

        in_progress_count = sum(
            task.status == Task.Status.IN_PROGRESS
            for task in tasks
        )

        completed_count = sum(
            task.status == Task.Status.COMPLETE
            for task in tasks
        )

        progress = (
            completed_count / total * 100
            if total else 0
        )

        filled = int(progress / 5)

        progress_bar = (
            "#" * filled +
            "-" * (20 - filled)
        )

        separator = "=" * 64

        lines = [
            separator,
            "             FACTWISE PROJECT PLANNER",
            "                 PROJECT BOARD REPORT",
            separator,
            "",
            f"Board ID     : {board.id}",
            f"Board Name   : {board.name}",
            f"Team         : {board.team.name}",
            f"Description  : {board.description}",
            f"Status       : {board.status}",
            f"Created At   : {board.creation_time.isoformat()}",
            f"Closed At    : {board.end_time.isoformat() if board.end_time else 'Not closed'}",
            f"Exported At  : {timezone.now().isoformat()}",
            "",
            separator,
            "TASK SUMMARY",
            separator,
            f"Total Tasks  : {total}",
            f"Open         : {open_count}",
            f"In Progress  : {in_progress_count}",
            f"Completed    : {completed_count}",
            "",
            f"Progress     : [{progress_bar}] {progress:.1f}%",
            "",
            separator,
            "TASK DETAILS",
            separator
        ]

        if not tasks:
            lines.append("No tasks available.")

        for index, task in enumerate(tasks, start=1):

            lines.extend([
                "",
                f"Task {index}: {task.title}",
                "-" * 64,
                f"Task ID      : {task.id}",
                f"Description  : {task.description}",
                f"Assigned To  : {task.user.display_name}",
                f"Username     : {task.user.name}",
                f"Status       : {task.status}",
                f"Created At   : {task.creation_time.isoformat()}"
            ])

        lines.extend([
            "",
            separator,
            "              END OF BOARD REPORT",
            separator
        ])

        output_dir = Path(
            settings.BASE_DIR
        ) / "out"

        filename = (
            f"board_{board.id}_{uuid4().hex}.txt"
        )

        output_path = output_dir / filename

        try:
            output_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            output_path.write_text(
                "\n".join(lines) + "\n",
                encoding="utf-8"
            )

        except OSError as exc:

            raise PlannerError(
                "Unable to export board report."
            ) from exc

        return json_response({
            "out_file": filename
        })