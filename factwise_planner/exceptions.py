class PlannerError(Exception):
    """Base exception for planner-related errors."""

    status_code = 400


class ValidationError(PlannerError):
    """Raised when input data is invalid."""

    status_code = 400


class NotFoundError(PlannerError):
    """Raised when a requested resource does not exist."""

    status_code = 404


class ConflictError(PlannerError):
    """Raised when a resource or operation causes a conflict."""

    status_code = 409


class BusinessRuleError(PlannerError):
    """Raised when an operation violates a business rule."""

    status_code = 400