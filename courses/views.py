from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import filters, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from users.permissions import IsInstructor, is_admin
from .models import Course, Lesson
from .permissions import IsCourseOwnerOrAdmin
from .serializers import CourseSerializer, LessonSerializer


def visible_courses(user):
    """Admin: all. Instructor: published + own. Learner: published only."""
    qs = Course.objects.select_related("instructor").prefetch_related("lessons")
    if is_admin(user):
        return qs
    if user.role == "instructor":
        return qs.filter(Q(status=Course.Status.Published) | Q(instructor=user))
    return qs.filter(status=Course.Status.Published)


class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["title", "description"]

    def get_queryset(self):
        return visible_courses(self.request.user)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsInstructor(), IsCourseOwnerOrAdmin()]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer

    def get_course(self):
        return get_object_or_404(
            visible_courses(self.request.user), pk=self.kwargs["course_pk"]
        )

    def get_queryset(self):
        return Lesson.objects.filter(course=self.get_course())

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["course"] = self.get_course()
        return context

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsInstructor(), IsCourseOwnerOrAdmin()]

    def perform_create(self, serializer):
        course = self.get_course()
        user = self.request.user
        if not (is_admin(user) or course.instructor_id == user.id):
            raise PermissionDenied("You can only add lessons to your own courses.")
        serializer.save(course=course)