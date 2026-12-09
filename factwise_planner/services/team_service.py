from django.db import IntegrityError, transaction

from team_base import TeamBase

from ..models import User, Team, TeamMembership, Task

from ..exceptions import (
    ConflictError,
    BusinessRuleError,
    NotFoundError
)

from ..validators import (
    parse_request,
    require_fields,
    validate_string,
    validate_object,
    validate_user_list
)

from ..utils import (
    json_response,
    get_object,
    serialize_team,
    serialize_team_member
)


class TeamService(TeamBase):
    """Concrete implementation of team management APIs."""

    MAX_MEMBERS = 50

    def create_team(self, request: str) -> str:
        """Create a team and include its admin as a member."""

        data = parse_request(request)

        require_fields(
            data, ["name", "description", "admin"]
        )

        name = validate_string(
            data["name"], "name", 64
        )

        description = validate_string(
            data["description"],
            "description",
            128,
            allow_empty=True
        )

        admin = get_object(
            User, data["admin"], "user"
        )

        if Team.objects.filter(name=name).exists():
            raise ConflictError(
                "Team name already exists."
            )

        try:
            with transaction.atomic():

                team = Team.objects.create(
                    name=name,
                    description=description,
                    admin=admin
                )

                TeamMembership.objects.create(
                    team=team,
                    user=admin
                )

        except IntegrityError as exc:
            raise ConflictError(
                "Unable to create team due to a data conflict."
            ) from exc

        return json_response({
            "id": str(team.id)
        })

    def list_teams(self) -> str:
        """Return all available teams."""

        teams = Team.objects.all().order_by(
            "creation_time", "id"
        )

        return json_response([
            serialize_team(team)
            for team in teams
        ])

    def describe_team(self, request: str) -> str:
        """Return details of a particular team."""

        data = parse_request(request)

        require_fields(data, ["id"])

        team = get_object(
            Team, data["id"], "team"
        )

        return json_response(
            serialize_team(team)
        )

    @transaction.atomic
    def update_team(self, request: str) -> str:
        """Update team details and its admin."""

        data = parse_request(request)

        require_fields(data, ["id", "team"])

        team_data = validate_object(
            data["team"], "team"
        )

        require_fields(
            team_data,
            ["name", "description", "admin"]
        )

        team = get_object(
            Team, data["id"], "team"
        )

        name = validate_string(
            team_data["name"], "name", 64
        )

        description = validate_string(
            team_data["description"],
            "description",
            128,
            allow_empty=True
        )

        admin = get_object(
            User, team_data["admin"], "user"
        )

        if Team.objects.filter(
            name=name
        ).exclude(pk=team.pk).exists():

            raise ConflictError(
                "Team name already exists."
            )

        is_member = team.members.filter(
            pk=admin.pk
        ).exists()

        if not is_member:

            if team.members.count() >= self.MAX_MEMBERS:
                raise BusinessRuleError(
                    "Team has reached its member limit."
                )

            TeamMembership.objects.create(
                team=team,
                user=admin
            )

        team.name = name
        team.description = description
        team.admin = admin

        try:
            with transaction.atomic():

                team.save(update_fields=[
                    "name",
                    "description",
                    "admin"
                ])

        except IntegrityError as exc:
            raise ConflictError(
                "Unable to update team due to a data conflict."
            ) from exc

        return json_response({})

    @transaction.atomic
    def add_users_to_team(self, request: str) -> str:
        """Add existing users to a team."""

        data = parse_request(request)

        require_fields(data, ["id", "users"])

        team = get_object(
            Team, data["id"], "team"
        )

        user_ids = validate_user_list(
            data["users"],
            self.MAX_MEMBERS
        )

        users = User.objects.in_bulk(user_ids)

        if len(users) != len(user_ids):
            raise NotFoundError(
                "One or more users do not exist."
            )

        existing_ids = set(
            team.members.values_list(
                "id", flat=True
            )
        )

        new_ids = set(user_ids) - existing_ids

        if len(existing_ids) + len(new_ids) > self.MAX_MEMBERS:

            raise BusinessRuleError(
                "A team cannot have more than 50 members."
            )

        TeamMembership.objects.bulk_create([
            TeamMembership(
                team=team,
                user_id=user_id
            )
            for user_id in new_ids
        ])

        return json_response({})

    @transaction.atomic
    def remove_users_from_team(self, request: str) -> str:
        """Remove users without breaking team consistency."""

        data = parse_request(request)

        require_fields(data, ["id", "users"])

        team = get_object(
            Team, data["id"], "team"
        )

        user_ids = validate_user_list(
            data["users"],
            self.MAX_MEMBERS
        )

        if team.admin_id in user_ids:
            raise BusinessRuleError(
                "Team admin cannot be removed."
            )

        users = User.objects.in_bulk(user_ids)

        if len(users) != len(user_ids):
            raise NotFoundError(
                "One or more users do not exist."
            )

        existing_ids = set(
            team.members.values_list(
                "id", flat=True
            )
        )

        if not set(user_ids).issubset(existing_ids):
            raise BusinessRuleError(
                "One or more users are not team members."
            )

        has_incomplete_tasks = Task.objects.filter(
            board__team=team,
            user_id__in=user_ids
        ).exclude(
            status=Task.Status.COMPLETE
        ).exists()

        if has_incomplete_tasks:
            raise BusinessRuleError(
                "Users with incomplete tasks cannot be removed."
            )

        TeamMembership.objects.filter(
            team=team,
            user_id__in=user_ids
        ).delete()

        return json_response({})

    def list_team_users(self, request: str) -> str:
        """Return all members of a team."""

        data = parse_request(request)

        require_fields(data, ["id"])

        team = get_object(
            Team, data["id"], "team"
        )

        users = team.members.all().order_by(
            "name", "id"
        )

        return json_response([
            serialize_team_member(user)
            for user in users
        ])