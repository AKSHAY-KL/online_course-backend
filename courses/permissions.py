from rest_framework.permissions import BasePermission
from users.permissions import is_admin


class IsCourseOwnerOrAdmin(BasePermission):
    """Object-level: works for a Course or a Lesson."""

    def has_object_permission(self, request, view, obj):
        course = getattr(obj, "course", obj)
        return is_admin(request.user) or course.instructor_id == request.user.id