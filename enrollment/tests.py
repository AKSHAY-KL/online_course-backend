from rest_framework.test import APITestCase

from courses.models import Course, Lesson
from users.models import User
from .models import Certificate, Enrollment, LessonProgress


class LearnerFlowTests(APITestCase):
    def setUp(self):
        self.instructor = User.objects.create_user("priya", password="pass12345", role="instructor")
        self.learner = User.objects.create_user("rahul", password="pass12345", role="learner")
        self.course = Course.objects.create(
            title="Python", instructor=self.instructor, status="published"
        )
        # sequence 1 required, 2 optional, 3 required
        self.l1 = Lesson.objects.create(course=self.course, title="Intro", sequence=1, is_required=True)
        self.l2 = Lesson.objects.create(course=self.course, title="Bonus", sequence=2, is_required=False)
        self.l3 = Lesson.objects.create(course=self.course, title="Loops", sequence=3, is_required=True)
        self.client.force_authenticate(self.learner)

    def enroll(self):
        return self.client.post(f"/api/courses/{self.course.id}/enroll/")

    def complete(self, lesson):
        return self.client.post(
            f"/api/courses/{self.course.id}/lessons/{lesson.id}/complete/"
        )

    def test_enroll_in_published_course(self):
        self.assertEqual(self.enroll().status_code, 201)

    def test_duplicate_enrollment_is_rejected(self):
        self.enroll()
        self.assertEqual(self.enroll().status_code, 409)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_cannot_enroll_in_draft_course(self):
        self.course.status = "draft"
        self.course.save()
        self.assertEqual(self.enroll().status_code, 404)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_instructor_cannot_enroll(self):
        self.client.force_authenticate(self.instructor)
        self.assertEqual(self.enroll().status_code, 403)

    def test_cannot_complete_without_enrollment(self):
        self.assertEqual(self.complete(self.l1).status_code, 403)

    def test_cannot_skip_ahead(self):
        self.enroll()
        self.assertEqual(self.complete(self.l3).status_code, 403)
        self.assertEqual(LessonProgress.objects.count(), 0)

    def test_optional_lesson_does_not_block(self):
        self.enroll()
        self.complete(self.l1)
        self.assertEqual(self.complete(self.l3).status_code, 200)

    def test_completing_twice_is_idempotent(self):
        self.enroll()
        first = self.complete(self.l1)
        second = self.complete(self.l1)
        self.assertTrue(first.data["newly_completed"])
        self.assertFalse(second.data["newly_completed"])
        self.assertEqual(LessonProgress.objects.count(), 1)

    def test_progress_uses_required_lessons_only(self):
        self.enroll()
        r = self.complete(self.l1)
        self.assertEqual(r.data["progress_percentage"], 50.0)
        r = self.complete(self.l3)
        self.assertEqual(r.data["progress_percentage"], 100.0)

    def test_progress_ignores_client_value(self):
        self.enroll()
        r = self.client.post(
            f"/api/courses/{self.course.id}/lessons/{self.l1.id}/complete/",
            {"progress_percentage": 100},
        )
        self.assertEqual(r.data["progress_percentage"], 50.0)

    def test_progress_endpoint(self):
        self.enroll()
        self.complete(self.l1)
        eid = Enrollment.objects.get().id
        r = self.client.get(f"/api/enrollments/{eid}/progress/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["progress_percentage"], 50.0)

    def test_no_certificate_until_required_lessons_done(self):
        self.enroll()
        self.complete(self.l1)
        eid = Enrollment.objects.get().id
        r = self.client.get(f"/api/enrollments/{eid}/certificate/")
        self.assertEqual(r.status_code, 404)

    def test_certificate_issued_once_after_all_required(self):
        self.enroll()
        self.complete(self.l1)
        self.complete(self.l3)
        self.complete(self.l3)
        self.complete(self.l1)
        self.assertEqual(Certificate.objects.count(), 1)
        eid = Enrollment.objects.get().id
        r = self.client.get(f"/api/enrollments/{eid}/certificate/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("reference", r.data)

    def test_other_learner_cannot_see_my_certificate(self):
        self.enroll()
        self.complete(self.l1)
        self.complete(self.l3)
        eid = Enrollment.objects.get().id
        other = User.objects.create_user("anita", password="pass12345", role="learner")
        self.client.force_authenticate(other)
        r = self.client.get(f"/api/enrollments/{eid}/certificate/")
        self.assertEqual(r.status_code, 404)