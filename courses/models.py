from django.db import models
from django.conf import settings

# Create your models here.
class Course(models.Model):
    class Status(models.TextChoices):
        Draft='draft'
        Published='published'
        Archived='archived'
    title=models.CharField(max_length=200)
    description=models.TextField(blank=True)
    instructor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='courses')
    # duration=models.CharField(max_length=4)
    status=models.CharField(max_length=20,choices=Status,default=Status.Draft)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name='lessons')
    title=models.CharField(max_length=200)
    content=models.TextField(blank=True)
    sequence=models.PositiveIntegerField()
    is_required=models.BooleanField(default=True)
    class Meta:
        ordering=['sequence']
        constraints=[models.UniqueConstraint(fields=['course','sequence'],name='unique_lesson_sequence')]


    def __str__(self):
        return self.title
    