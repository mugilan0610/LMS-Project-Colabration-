from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from django.utils.decorators import method_decorator
from django.views import View
from .models import *
from .forms import *


class BaseRoleView(View):
    required_role = None

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        if self.required_role and request.user.role != self.required_role:
            messages.error(request, "Access denied!")
            return redirect('landing')
        return super().dispatch(request, *args, **kwargs)


class LandingView(View):
    def get(self, request):
        return render(request, 'landing.html')


class LoginView(View):
    def get(self, request):
        form = LoginForm()
        return render(request, 'login.html', {'form': form})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            redirect_urls = {
                'student': 'student_dashboard',
                'staff': 'staff_dashboard',
                'admin': 'admin_dashboard',
            }
            return redirect(redirect_urls.get(user.role, 'landing'))
        messages.error(request, "Invalid credentials!")
        return render(request, 'login.html', {'form': form})


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('landing')


class StudentDashboardView(BaseRoleView):
    required_role = 'student'

    def get(self, request):
        profile = request.user.student_profile
        courses = Course.objects.filter(batches__students=profile).distinct()
        queries = request.user.queries.all().order_by('-created_at')
        context = {
            'courses': courses,
            'queries': queries,
        }
        return render(request, 'student_dashboard.html', context)


class CourseDetailView(BaseRoleView):
    required_role = 'student'

    def get(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        lessons = course.lessons.all()
        comments = course.comments.all().order_by('-created_at')
        avg_rating = course.ratings.aggregate(Avg('score'))['score__avg'] or 0
        user_rating = course.ratings.filter(student=request.user).first()
        context = {
            'course': course,
            'lessons': lessons,
            'comments': comments,
            'avg_rating': round(avg_rating, 1),
            'comment_form': CommentForm(),
            'rating_form': RatingForm(instance=user_rating) if user_rating else RatingForm(),
            'query_form': QueryForm(),
        }
        return render(request, 'course_detail.html', context)

    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        action = request.POST.get('action')
        if action == 'comment':
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.course = course
                comment.student = request.user
                comment.save()
                messages.success(request, "Comment added!")
        elif action == 'rating':
            rating, created = Rating.objects.update_or_create(
                course=course,
                student=request.user,
                defaults={'score': request.POST.get('score')}
            )
            messages.success(request, "Rating submitted!")
        elif action == 'query':
            form = QueryForm(request.POST)
            if form.is_valid():
                query = form.save(commit=False)
                query.student = request.user
                query.save()
                messages.success(request, "Query submitted!")
        return redirect('course_detail', pk=pk)


class StaffDashboardView(BaseRoleView):
    required_role = 'staff'

    def get(self, request):
        batches = request.user.managed_batches.all()
        tasks = request.user.tasks.all().order_by('-created_at')
        lessons = request.user.lessons.all().order_by('-created_at')
        context = {
            'batches': batches,
            'tasks': tasks,
            'lessons': lessons,
        }
        return render(request, 'staff_dashboard.html', context)


class StaffLessonView(BaseRoleView):
    required_role = 'staff'

    def get(self, request):
        form = LessonForm()
        form.fields['course'].queryset = Course.objects.all()
        return render(request, 'staff_lesson.html', {'form': form})

    def post(self, request):
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.created_by = request.user
            lesson.save()
            messages.success(request, "Lesson added!")
            return redirect('staff_dashboard')
        return render(request, 'staff_lesson.html', {'form': form})


class StaffBatchView(BaseRoleView):
    required_role = 'staff'

    def get(self, request):
        form = BatchForm()
        return render(request, 'staff_batch.html', {'form': form})

    def post(self, request):
        form = BatchForm(request.POST)
        if form.is_valid():
            batch = form.save(commit=False)
            batch.staff = request.user
            batch.save()
            messages.success(request, "Batch created!")
            return redirect('staff_dashboard')
        return render(request, 'staff_batch.html', {'form': form})


class StaffTaskView(BaseRoleView):
    required_role = 'staff'

    def get(self, request):
        form = TaskForm()
        form.fields['batch'].queryset = request.user.managed_batches.all()
        return render(request, 'staff_task.html', {'form': form})

    def post(self, request):
        form = TaskForm(request.POST)
        form.fields['batch'].queryset = request.user.managed_batches.all()
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            messages.success(request, "Task assigned!")
            return redirect('staff_dashboard')
        return render(request, 'staff_task.html', {'form': form})


class StaffAttendanceView(BaseRoleView):
    required_role = 'staff'

    def get(self, request):
        form = AttendanceForm()
        staff_batches = request.user.managed_batches.all()
        form.fields['batch'].queryset = staff_batches
        form.fields['student'].queryset = StudentProfile.objects.filter(batch__in=staff_batches)
        return render(request, 'staff_attendance.html', {'form': form})

    def post(self, request):
        form = AttendanceForm(request.POST)
        staff_batches = request.user.managed_batches.all()
        form.fields['batch'].queryset = staff_batches
        form.fields['student'].queryset = StudentProfile.objects.filter(batch__in=staff_batches)
        if form.is_valid():
            attendance = form.save(commit=False)
            attendance.marked_by = request.user
            attendance.save()
            messages.success(request, "Attendance marked!")
            return redirect('staff_dashboard')
        return render(request, 'staff_attendance.html', {'form': form})


class AdminDashboardView(BaseRoleView):
    required_role = 'admin'

    def get(self, request):
        courses = Course.objects.all().order_by('-created_at')
        total_students = StudentProfile.objects.count()
        total_staff = StaffProfile.objects.count()
        total_courses = courses.count()
        context = {
            'courses': courses,
            'total_students': total_students,
            'total_staff': total_staff,
            'total_courses': total_courses,
        }
        return render(request, 'admin_dashboard.html', context)


class AdminCourseView(BaseRoleView):
    required_role = 'admin'

    def get(self, request, pk=None):
        course = get_object_or_404(Course, pk=pk) if pk else None
        form = CourseForm(instance=course)
        return render(request, 'admin_course.html', {'form': form, 'course': course})

    def post(self, request, pk=None):
        course = get_object_or_404(Course, pk=pk) if pk else None
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            course = form.save(commit=False)
            course.created_by = request.user
            course.save()
            action = "updated" if pk else "created"
            messages.success(request, f"Course {action}!")
            return redirect('admin_dashboard')
        return render(request, 'admin_course.html', {'form': form, 'course': course})


class AdminDeleteCourseView(BaseRoleView):
    required_role = 'admin'

    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        course.delete()
        messages.success(request, "Course deleted!")
        return redirect('admin_dashboard')
