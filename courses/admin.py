from django.contrib import admin
from .models import *

class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'instructor', 'status', 'created_at']

class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'sequence', 'is_required']

# Register your models here.
admin.site.register(Course,CourseAdmin)
admin.site.register(Lesson)