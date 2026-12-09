import json
from uuid import UUID

from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .exceptions import ValidationError


def parse_request(request):
    """Convert a JSON string into a dictionary."""

    if not isinstance(request, str):
        raise ValidationError("Request must be a JSON string.")

    try:
        data = json.loads(request)

    except json.JSONDecodeError:
        raise ValidationError("Invalid JSON format.")

    if not isinstance(data, dict):
        raise ValidationError("Request must be a JSON object.")

    return data


def require_fields(data, fields):
    """Check whether all required fields are present."""

    for field in fields:
        if field not in data:
            raise ValidationError(
                f"Missing required field: {field}"
            )


def validate_string(value, field, max_length, allow_empty=False):
    """Validate a string and its maximum length."""

    if not isinstance(value, str):
        raise ValidationError(
            f"{field} must be a string."
        )

    if not allow_empty and not value.strip():
        raise ValidationError(
            f"{field} cannot be empty."
        )

    if len(value) > max_length:
        raise ValidationError(
            f"{field} cannot exceed {max_length} characters."
        )

    return value


def validate_uuid(value, field="id"):
    """Validate and return a UUID."""

    if not isinstance(value, str):
        raise ValidationError(
            f"{field} must be a UUID string."
        )

    try:
        return UUID(value)

    except ValueError:
        raise ValidationError(
            f"{field} must be a valid UUID."
        )


def validate_user_list(users, max_users=50):
    """Validate a list of user identifiers."""

    if not isinstance(users, list):
        raise ValidationError(
            "users must be a list."
        )

    if len(users) > max_users:
        raise ValidationError(
            f"A maximum of {max_users} users is allowed."
        )

    user_ids = [
        validate_uuid(user_id, "user_id")
        for user_id in users
    ]

    if len(user_ids) != len(set(user_ids)):
        raise ValidationError(
            "Duplicate user IDs are not allowed."
        )

    return user_ids


def validate_datetime(value, field="creation_time"):
    """Validate an ISO 8601 datetime string."""

    if not isinstance(value, str):
        raise ValidationError(
            f"{field} must be a datetime string."
        )

    try:
        result = parse_datetime(value)

    except ValueError:
        raise ValidationError(
            f"{field} contains an invalid datetime."
        )

    if result is None:
        raise ValidationError(
            f"{field} must be a valid ISO 8601 datetime."
        )

    if timezone.is_naive(result):
        result = timezone.make_aware(result)

    return result


def validate_choice(value, choices, field):
    """Check whether a value belongs to allowed choices."""

    if not isinstance(value, str) or value not in choices:
        allowed = ", ".join(choices)

        raise ValidationError(
            f"{field} must be one of: {allowed}."
        )

    return value


def validate_object(value, field):
    """Validate a nested JSON object."""

    if not isinstance(value, dict):
        raise ValidationError(
            f"{field} must be a JSON object."
        )

    return value