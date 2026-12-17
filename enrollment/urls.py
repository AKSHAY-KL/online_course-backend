from django.urls import path
from .views import (CertificateView, CompleteLessonView, EnrollView,
                    MyEnrollmentsView, ProgressView)

urlpatterns = [
    path("courses/<int:course_pk>/enroll/", EnrollView.as_view()),
    path("courses/<int:course_pk>/lessons/<int:lesson_pk>/complete/",
         CompleteLessonView.as_view()),
    path("enrollments/", MyEnrollmentsView.as_view()),
    path("enrollments/<int:pk>/progress/", ProgressView.as_view()),
    path("enrollments/<int:pk>/certificate/", CertificateView.as_view()),
]