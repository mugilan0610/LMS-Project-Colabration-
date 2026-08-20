#!/usr/bin/env python
"""Quick setup script for LMS Portal"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from lms.models import *

# Create demo data if not exists
if not User.objects.filter(username='admin').exists():
    print("Creating admin user...")
    User.objects.create_superuser('admin', 'admin@test.com', 'admin', role='admin')

if not User.objects.filter(username='student').exists():
    print("Creating student user...")
    student_user = User.objects.create_user('student', 'student@test.com', 'student', role='student')
    StudentProfile.objects.create(user=student_user, roll_number='STU001')

if not User.objects.filter(username='staff').exists():
    print("Creating staff user...")
    staff_user = User.objects.create_user('staff', 'staff@test.com', 'staff', role='staff')
    StaffProfile.objects.create(user=staff_user, employee_id='EMP001', department='IT')

# Create sample course and batch
staff_user = User.objects.get(username='staff')
student_user = User.objects.get(username='student')

if not Course.objects.filter(title='Python Programming').exists():
    print("Creating sample course...")
    course = Course.objects.create(title='Python Programming', description='Learn Python from scratch', created_by=staff_user)
    batch = Batch.objects.create(name='Python Batch A', course=course, staff=staff_user, start_date='2026-09-01', end_date='2026-12-01')

    student_user.student_profile.batch = batch
    student_user.student_profile.save()

    Lesson.objects.create(course=course, title='Introduction to Python', content='Python is a powerful programming language...', created_by=staff_user)
    Lesson.objects.create(course=course, title='Variables and Data Types', content='In Python, variables are created when you assign a value...', created_by=staff_user)

print("Setup complete! Run: python manage.py runserver")
