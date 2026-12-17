from django.test import TestCase

# Create your tests here.
from rest_framework.test import APITestCase

from courses.models import Course, Lesson
from users.models import User


class CourseOwnershipTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("priya", password="pass12345", role="instructor")
        self.other = User.objects.create_user("arun", password="pass12345", role="instructor")
        self.admin = User.objects.create_user("boss", password="pass12345", role="admin")
        self.learner = User.objects.create_user("rahul", password="pass12345", role="learner")
        self.course = Course.objects.create(title="Python", instructor=self.owner, status="published")
        self.draft = Course.objects.create(title="Secret", instructor=self.owner, status="draft")

    def patch(self, user, course=None):
        self.client.force_authenticate(user)
        course = course or self.course
        return self.client.patch(f"/api/courses/{course.id}/", {"title": "Changed"})

    def test_owner_can_edit(self):
        self.assertEqual(self.patch(self.owner).status_code, 200)

    def test_other_instructor_cannot_edit(self):
        self.assertEqual(self.patch(self.other).status_code, 403)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Python")

    def test_admin_can_edit_any_course(self):
        self.assertEqual(self.patch(self.admin).status_code, 200)

    def test_learner_cannot_create_course(self):
        self.client.force_authenticate(self.learner)
        r = self.client.post("/api/courses/", {"title": "X"})
        self.assertEqual(r.status_code, 403)

    def test_other_instructor_cannot_add_lesson(self):
        self.client.force_authenticate(self.other)
        r = self.client.post(
            f"/api/courses/{self.course.id}/lessons/",
            {"title": "L", "sequence": 1, "is_required": True},
        )
        self.assertEqual(r.status_code, 403)

    def test_duplicate_sequence_rejected(self):
        Lesson.objects.create(course=self.course, title="A", sequence=1)
        self.client.force_authenticate(self.owner)
        r = self.client.post(
            f"/api/courses/{self.course.id}/lessons/",
            {"title": "B", "sequence": 1, "is_required": True},
        )
        self.assertEqual(r.status_code, 400)

    def test_learner_sees_only_published(self):
        self.client.force_authenticate(self.learner)
        titles = [c["title"] for c in self.client.get("/api/courses/").data]
        self.assertEqual(titles, ["Python"])
        r = self.client.get(f"/api/courses/{self.draft.id}/")
        self.assertEqual(r.status_code, 404)

    def test_search(self):
        self.client.force_authenticate(self.learner)
        r = self.client.get("/api/courses/?search=pyth")
        self.assertEqual(len(r.data), 1)

    def test_requires_login(self):
        self.assertEqual(self.client.get("/api/courses/").status_code, 401)