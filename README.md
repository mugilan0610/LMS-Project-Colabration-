# LMS Portal - Django Learning Management System

A complete Learning Management System built with Django following SOLID principles and OOP architecture.

## Features

### Student Panel
- View enrolled courses and lessons
- Add comments on courses
- Rate courses (1-5 stars)
- Submit queries

### Staff Panel
- Add lessons to courses
- Create batches
- Assign tasks to batches
- Mark student attendance

### Admin Panel
- Add/Edit/Delete courses
- View system statistics
- Cannot modify student comments or ratings (restricted)

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py makemigrations
python manage.py migrate

# 3. Create superuser (Admin)
python manage.py createsuperuser
# Use username: admin, password: admin

# 4. Create demo users via shell
python manage.py shell
```

```python
# Run this in Django shell:
from lms.models import *

student_user = User.objects.create_user('student', 'student@test.com', 'student', role='student')
staff_user = User.objects.create_user('staff', 'staff@test.com', 'staff', role='staff')

StudentProfile.objects.create(user=student_user, roll_number='STU001')
StaffProfile.objects.create(user=staff_user, employee_id='EMP001', department='IT')

course = Course.objects.create(title='Python Programming', description='Learn Python from scratch', created_by=staff_user)
batch = Batch.objects.create(name='Python Batch A', course=course, staff=staff_user, start_date='2026-09-01', end_date='2026-12-01')

student_user.student_profile.batch = batch
student_user.student_profile.save()
```

```bash
# 5. Run server
python manage.py runserver

# 6. Open browser
# http://127.0.0.1:8000/
```

## Demo Login Credentials

| Role     | Username | Password |
|----------|----------|----------|
| Student  | student  | student  |
| Staff    | staff    | staff    |
| Admin    | admin    | admin    |

## Project Structure

```
lms_project/
├── manage.py
├── requirements.txt
├── lms_project/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── lms/
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── forms.py
    ├── admin.py
    └── templates/
        ├── base.html
        ├── landing.html
        ├── login.html
        ├── student_dashboard.html
        ├── course_detail.html
        ├── staff_dashboard.html
        ├── staff_lesson.html
        ├── staff_batch.html
        ├── staff_task.html
        ├── staff_attendance.html
        ├── admin_dashboard.html
        └── admin_course.html
```

## SOLID Principles Applied

- **SRP**: Each model/view handles one responsibility
- **OCP**: BaseRoleView extended without modification
- **LSP**: All role views properly substitute base view
- **ISP**: Separate StudentProfile/StaffProfile models
- **DIP**: Views depend on abstract BaseRoleView
