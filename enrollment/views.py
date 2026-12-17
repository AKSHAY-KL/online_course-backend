from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from courses.models import Lesson
from courses.views import visible_courses
from users.models import User
from . import services
from .models import Enrollment
from .serializers import CertificateSerializer, EnrollmentSerializer


class EnrollView(APIView):
    def post(self, request, course_pk):
        if request.user.role != User.Role.Learner:
            raise PermissionDenied("Only learners can enroll in courses.")
        course = get_object_or_404(visible_courses(request.user), pk=course_pk)
        enrollment = services.enroll(request.user, course)
        return Response(EnrollmentSerializer(enrollment).data,
                        status=status.HTTP_201_CREATED)


class CompleteLessonView(APIView):
    def post(self, request, course_pk, lesson_pk):
        enrollment = Enrollment.objects.filter(
            user=request.user, course_id=course_pk
        ).first()
        if enrollment is None:
            raise PermissionDenied("You are not enrolled in this course.")
        lesson = get_object_or_404(Lesson, pk=lesson_pk, course_id=course_pk)

        created, certificate = services.complete_lesson(enrollment, lesson)
        return Response({
            "lesson": lesson.id,
            "newly_completed": created,
            **services.get_progress(enrollment),
            "certificate_reference": str(certificate.reference) if certificate else None,
        })


class MyEnrollmentsView(APIView):
    def get(self, request):
        enrollments = (Enrollment.objects.filter(user=request.user)
                       .select_related("course", "certificate"))
        return Response(EnrollmentSerializer(enrollments, many=True).data)


class ProgressView(APIView):
    def get(self, request, pk):
        enrollment = get_object_or_404(Enrollment, pk=pk, user=request.user)
        return Response(services.get_progress(enrollment))


class CertificateView(APIView):
    def get(self, request, pk):
        enrollment = get_object_or_404(Enrollment, pk=pk, user=request.user)
        if not hasattr(enrollment, "certificate"):
            raise NotFound("Certificate not available yet.")
        return Response(CertificateSerializer(enrollment.certificate).data)