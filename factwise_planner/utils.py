import json

from django.core.serializers.json import DjangoJSONEncoder

from .exceptions import NotFoundError
from .validators import validate_uuid


def json_response(data):
    """Convert Python data into a JSON string."""

    return json.dumps(
        data,
        cls=DjangoJSONEncoder,
        ensure_ascii=False
    )


def get_object(model, object_id, resource_name):
    """Retrieve an object or raise a custom exception."""

    validated_id = validate_uuid(
        object_id,
        f"{resource_name}_id"
    )

    try:
        return model.objects.get(pk=validated_id)

    except model.DoesNotExist:
        raise NotFoundError(
            f"{resource_name.capitalize()} not found."
        )


def serialize_user(user):
    """Convert a User object into API response data."""

    return {
        "name": user.name,
        "display_name": user.display_name,
        "creation_time": user.creation_time.isoformat()
    }


def serialize_team(team):
    """Convert a Team object into API response data."""

    return {
        "name": team.name,
        "description": team.description,
        "creation_time": team.creation_time.isoformat(),
        "admin": str(team.admin_id)
    }


def serialize_team_member(user):
    """Convert a team member into API response data."""

    return {
        "id": str(user.id),
        "name": user.name,
        "display_name": user.display_name
    }


def serialize_user_team(team):
    """Convert a user's team into API response data."""

    return {
        "name": team.name,
        "description": team.description,
        "creation_time": team.creation_time.isoformat()
    }


def serialize_board(board):
    """Convert a board into API response data."""

    return {
        "id": str(board.id),
        "name": board.name
    }