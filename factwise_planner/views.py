import logging

from functools import wraps

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .exceptions import PlannerError

from .services.user_service import UserService
from .services.team_service import TeamService
from .services.board_service import BoardService


logger = logging.getLogger(__name__)

user_service = UserService()
team_service = TeamService()
board_service = BoardService()


def api_endpoint(
    service_method,
    http_method="POST",
    success_status=200
):
    """Convert a service method into a Django HTTP view."""

    @csrf_exempt
    @wraps(service_method)
    def view(request):

        if request.method != http_method:

            response = JsonResponse({
                "error": {
                    "type": "MethodNotAllowed",
                    "message": f"Only {http_method} is allowed."
                }
            }, status=405)

            response["Allow"] = http_method

            return response

        try:

            if http_method == "GET":

                result = service_method()

            else:

                if request.content_type != "application/json":

                    return JsonResponse({
                        "error": {
                            "type": "UnsupportedMediaType",
                            "message": "Content-Type must be application/json."
                        }
                    }, status=415)

                body = request.body.decode("utf-8")

                result = service_method(body)

            return HttpResponse(
                result,
                content_type="application/json",
                status=success_status
            )

        except UnicodeDecodeError:

            return JsonResponse({
                "error": {
                    "type": "ValidationError",
                    "message": "Request must use UTF-8 encoding."
                }
            }, status=400)

        except PlannerError as exc:

            return JsonResponse({
                "error": {
                    "type": exc.__class__.__name__,
                    "message": str(exc)
                }
            }, status=exc.status_code)

        except Exception:

            logger.exception("Unexpected API error")

            return JsonResponse({
                "error": {
                    "type": "InternalServerError",
                    "message": "An unexpected error occurred."
                }
            }, status=500)

    return view


# Health Check

def health_check(request):

    return JsonResponse({
        "status": "ok",
        "application": "FactWise Project Planner"
    })


# User Management APIs

create_user = api_endpoint(
    user_service.create_user,
    success_status=201
)

list_users = api_endpoint(
    user_service.list_users,
    http_method="GET"
)

describe_user = api_endpoint(
    user_service.describe_user
)

update_user = api_endpoint(
    user_service.update_user
)

get_user_teams = api_endpoint(
    user_service.get_user_teams
)


# Team Management APIs

create_team = api_endpoint(
    team_service.create_team,
    success_status=201
)

list_teams = api_endpoint(
    team_service.list_teams,
    http_method="GET"
)

describe_team = api_endpoint(
    team_service.describe_team
)

update_team = api_endpoint(
    team_service.update_team
)

add_users_to_team = api_endpoint(
    team_service.add_users_to_team
)

remove_users_from_team = api_endpoint(
    team_service.remove_users_from_team
)

list_team_users = api_endpoint(
    team_service.list_team_users
)


# Board Management APIs

create_board = api_endpoint(
    board_service.create_board,
    success_status=201
)

close_board = api_endpoint(
    board_service.close_board
)

list_boards = api_endpoint(
    board_service.list_boards
)

export_board = api_endpoint(
    board_service.export_board
)


# Task Management APIs

add_task = api_endpoint(
    board_service.add_task,
    success_status=201
)

update_task_status = api_endpoint(
    board_service.update_task_status
)