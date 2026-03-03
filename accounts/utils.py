from __future__ import annotations

from functools import wraps

from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required

from .models import User


def is_admin(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_superuser or user.role == User.Role.ADMIN))


def is_organizer(user) -> bool:
    return bool(user and user.is_authenticated and user.role == User.Role.ORGANIZER)


def is_participant(user) -> bool:
    return bool(user and user.is_authenticated and user.role == User.Role.PARTICIPANT)


def role_required(*roles: str):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if is_admin(request.user):
                return view_func(request, *args, **kwargs)
            if request.user.role not in roles:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator

