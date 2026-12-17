from rest_framework import serializers
from .models import Certificate, Enrollment
from .services import get_progress


class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.ReadOnlyField(source="course.title")
    progress = serializers.SerializerMethodField()
    certificate_issued = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = ["id", "course", "course_title", "enrolled_at",
                  "progress", "certificate_issued"]

    def get_progress(self, obj):
        return get_progress(obj)

    def get_certificate_issued(self, obj):
        return hasattr(obj, "certificate")


class CertificateSerializer(serializers.ModelSerializer):
    learner = serializers.ReadOnlyField(source="enrollment.user.username")
    course = serializers.ReadOnlyField(source="enrollment.course.title")

    class Meta:
        model = Certificate
        fields = ["reference", "issued_at", "learner", "course"]