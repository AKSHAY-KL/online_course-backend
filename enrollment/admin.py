from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import *


class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'enrolled_at']


class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ['enrollment', 'lesson', 'completed_at']


class CertificateAdmin(admin.ModelAdmin):
    list_display = ['enrollment', 'reference', 'issued_at']
    readonly_fields = ['reference', 'issued_at']


admin.site.register(Enrollment, EnrollmentAdmin)
admin.site.register(LessonProgress, LessonProgressAdmin)
admin.site.register(Certificate, CertificateAdmin)