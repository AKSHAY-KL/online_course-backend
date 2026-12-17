from rest_framework import serializers
from .models import Course, Lesson


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "course", "title", "content", "sequence", "is_required"]
        read_only_fields = ["course"]

    def validate_sequence(self, value):
        course = self.context["course"]
        qs = Lesson.objects.filter(course=course, sequence=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A lesson with this sequence already exists in this course."
            )
        return value


class CourseSerializer(serializers.ModelSerializer):
    instructor = serializers.ReadOnlyField(source="instructor.username")
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            "id", "title", "description", "instructor",
            "status", "created_at", "lessons",
        ]
        read_only_fields = ["created_at"]