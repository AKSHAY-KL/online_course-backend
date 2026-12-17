from django.db import IntegrityError, transaction
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError

from courses.models import Course, Lesson
from .models import Certificate, Enrollment, LessonProgress


class Conflict(APIException):
    status_code = 409
    default_detail = "Conflict."
    default_code = "conflict"


def enroll(user, course):
    """Rule: published courses only, one enrollment per course."""
    if course.status != Course.Status.Published:
        raise ValidationError("Only published courses can be enrolled in.")
    try:
        with transaction.atomic():
            return Enrollment.objects.create(user=user, course=course)
    except IntegrityError:
        raise Conflict("You are already enrolled in this course.")


def _required_ids(course_id):
    return set(
        Lesson.objects.filter(course_id=course_id, is_required=True)
        .values_list("id", flat=True)
    )


def _completed_ids(enrollment):
    return set(
        LessonProgress.objects.filter(enrollment=enrollment)
        .values_list("lesson_id", flat=True)
    )


def can_access_lesson(enrollment, lesson):
    """Rule: all EARLIER REQUIRED lessons must be complete."""
    earlier_required = set(
        Lesson.objects.filter(
            course_id=enrollment.course_id,
            is_required=True,
            sequence__lt=lesson.sequence,
        ).values_list("id", flat=True)
    )
    return earlier_required <= _completed_ids(enrollment)


def get_progress(enrollment):
    """Percentage is calculated on the server, from required lessons only."""
    required = _required_ids(enrollment.course_id)
    done = len(required & _completed_ids(enrollment))
    total = len(required)
    percentage = round(done / total * 100, 2) if total else 0.0
    return {
        "completed_required_lessons": done,
        "total_required_lessons": total,
        "progress_percentage": percentage,
    }


def issue_certificate_if_eligible(enrollment):
    """Rule: all required lessons complete, and only ever one certificate."""
    required = _required_ids(enrollment.course_id)
    if not required or not required <= _completed_ids(enrollment):
        return None
    certificate, _ = Certificate.objects.get_or_create(enrollment=enrollment)
    return certificate


@transaction.atomic
def complete_lesson(enrollment, lesson):
    """Idempotent: completing twice changes nothing and creates no duplicates."""
    if lesson.course_id != enrollment.course_id:
        raise ValidationError("This lesson does not belong to the enrolled course.")
    if not can_access_lesson(enrollment, lesson):
        raise PermissionDenied("Complete the earlier required lessons first.")
    _, created = LessonProgress.objects.get_or_create(
        enrollment=enrollment, lesson=lesson
    )
    certificate = issue_certificate_if_eligible(enrollment)
    return created, certificate