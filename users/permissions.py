from rest_framework.permissions import BasePermission
from .models import User


def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.role == User.Role.Admin)


class IsInstructor(BasePermission):
    """Instructors and admins can use write endpoints."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user.is_authenticated
            and (is_admin(user) or user.role == User.Role.Instructor)
        )