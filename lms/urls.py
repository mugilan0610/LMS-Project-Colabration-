from django.urls import path
from .views import *

urlpatterns = [
    path('', LandingView.as_view(), name='landing'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('student/', StudentDashboardView.as_view(), name='student_dashboard'),
    path('student/course/<int:pk>/', CourseDetailView.as_view(), name='course_detail'),

    path('staff/', StaffDashboardView.as_view(), name='staff_dashboard'),
    path('staff/lesson/', StaffLessonView.as_view(), name='staff_lesson'),
    path('staff/batch/', StaffBatchView.as_view(), name='staff_batch'),
    path('staff/task/', StaffTaskView.as_view(), name='staff_task'),
    path('staff/attendance/', StaffAttendanceView.as_view(), name='staff_attendance'),

    path('admin-panel/', AdminDashboardView.as_view(), name='admin_dashboard'),
    path('admin/course/add/', AdminCourseView.as_view(), name='admin_course_add'),
    path('admin/course/edit/<int:pk>/', AdminCourseView.as_view(), name='admin_course_edit'),
    path('admin/course/delete/<int:pk>/', AdminDeleteCourseView.as_view(), name='admin_course_delete'),
]
