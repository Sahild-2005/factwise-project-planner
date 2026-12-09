from django.db import IntegrityError, transaction

from user_base import UserBase

from ..models import User

from ..exceptions import (
    ConflictError,
    BusinessRuleError
)

from ..validators import (
    parse_request,
    require_fields,
    validate_string,
    validate_object
)

from ..utils import (
    json_response,
    get_object,
    serialize_user,
    serialize_user_team
)


class UserService(UserBase):
    """Concrete implementation of user management APIs."""

    def create_user(self, request: str) -> str:
        """Create a new user with a unique username."""

        data = parse_request(request)

        require_fields(data, ["name", "display_name"])

        name = validate_string(
            data["name"], "name", 64
        )

        display_name = validate_string(
            data["display_name"], "display_name", 64
        )

        if User.objects.filter(name=name).exists():
            raise ConflictError("Username already exists.")

        try:
            with transaction.atomic():
                user = User.objects.create(
                    name=name,
                    display_name=display_name
                )

        except IntegrityError as exc:
            raise ConflictError(
                "Username already exists."
            ) from exc

        return json_response({
            "id": str(user.id)
        })

    def list_users(self) -> str:
        """Return all registered users."""

        users = User.objects.all().order_by(
            "creation_time", "id"
        )

        return json_response([
            serialize_user(user)
            for user in users
        ])

    def describe_user(self, request: str) -> str:
        """Return details of a particular user."""

        data = parse_request(request)

        require_fields(data, ["id"])

        user = get_object(
            User, data["id"], "user"
        )

        return json_response({
            "name": user.name,
            "description": user.display_name,
            "creation_time": user.creation_time.isoformat()
        })

    def update_user(self, request: str) -> str:
        """Update display name without changing username."""

        data = parse_request(request)

        require_fields(data, ["id", "user"])

        user_data = validate_object(
            data["user"], "user"
        )

        require_fields(
            user_data, ["name", "display_name"]
        )

        user = get_object(
            User, data["id"], "user"
        )

        name = validate_string(
            user_data["name"], "name", 64
        )

        display_name = validate_string(
            user_data["display_name"],
            "display_name",
            128
        )

        if name != user.name:
            raise BusinessRuleError(
                "Username cannot be changed."
            )

        user.display_name = display_name

        user.save(update_fields=["display_name"])

        return json_response({})

    def get_user_teams(self, request: str) -> str:
        """Return all teams associated with a user."""

        data = parse_request(request)

        require_fields(data, ["id"])

        user = get_object(
            User, data["id"], "user"
        )

        teams = user.teams.all().order_by(
            "creation_time", "id"
        )

        return json_response([
            serialize_user_team(team)
            for team in teams
        ])