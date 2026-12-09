import os

import django
from django.apps import apps


os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "factwise_config.settings"
)

if not apps.ready:
    django.setup()


from factwise_planner.services.user_service import UserService
from factwise_planner.services.team_service import TeamService
from factwise_planner.services.board_service import BoardService


__all__ = [
    "UserService",
    "TeamService",
    "BoardService"
]