Online Course Platform: Backend API

A small Django REST Framework backend for a training company. Learners enroll in published courses, work through lessons in sequence, track progress and earn a certificate. Instructors manage their own courses and lessons. Admins manage everything. No frontend is included.

Tech stack
Python 3.11, Django 5.1, Django REST Framework
SQLite (default; use PostgreSQL in production)
DRF Token authentication
Project layout
Folder	Purpose
myproject/	Settings and root URLs
users/	Custom User model with a role field, register view, permissions
courses/	Course and Lesson models, serializers, viewsets, ownership permission
enrollment/	Enrollment, LessonProgress, Certificate models, business rules in services.py, views

Business rules live in enrollment/services.py, so the views stay thin and the rules are easy to test.

Setup
bash
git clone https://github.com/AKSHAY-KL/online_course-backend.git
cd online_course-backend
python3 -m venv myvenv
source myvenv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py runserver

The API is served at http://127.0.0.1:8000/api/. The Django admin is at /admin/.

After creating the superuser, open /admin/, edit that user and set Role to Admin.
Running the tests
bash
python3 manage.py test

The suite covers: enrollment rules, lesson sequence rules, progress calculation, certificate issuance (including duplicates), and instructor ownership.

Roles

Roles are stored in User.role: learner (default), instructor, admin. This is a simplified role model on top of Django's auth.

Role	Can do
Learner	See published courses, enroll, complete lessons, view own progress and certificate
Instructor	Everything a learner can see, plus create and manage their own courses and lessons; sees their own drafts and archived courses
Admin	Manage all courses and lessons

Public registration can create learner or instructor. The admin role cannot be self-assigned (400).
Status codes used
Code	Meaning in this API
200 / 201 / 204	Success / created / deleted
400	Invalid input, or business rule failed (for example enrolling in an unpublished course, duplicate lesson sequence, invalid role)
401	Missing or invalid token
403	Authenticated but not allowed (wrong role, not the owner, not enrolled, or an earlier required lesson is not complete)
404	Not found, or hidden from you (draft courses are 404 to learners; other people's enrollments are 404)
409	Duplicate enrollment
