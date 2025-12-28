from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import AdminNotification
from .models import Course

User = get_user_model()


# =========================
# Helper Functions
# =========================
def is_admin(user):
    return user.is_authenticated and user.user_type == 'admin'


# =========================
# Template Views
# =========================
def home(request):
    """
    Redirect authenticated users to their respective dashboards.
    """
    if request.user.is_authenticated:
        role_redirects = {
            'admin': 'core:admin_dashboard_page',
            'hod': 'core:hod_dashboard',
            'staff': 'core:staff_dashboard',
            'student': 'core:student_dashboard',
        }
        return redirect(role_redirects.get(request.user.user_type, '/'))

    return render(request, 'core/home.html')


# =========================
# Simple content pages
# =========================
def about_page(request):
    return render(request, 'core/about.html')


def admissions_page(request):
    return render(request, 'core/admissions.html')


def academics_page(request):
    return render(request, 'core/academics.html')


def departments_page(request):
    return render(request, 'core/departments.html')


def campus_page(request):
    return render(request, 'core/campus.html')


def contact_page(request):
    return render(request, 'core/contact.html')


@login_required
def student_dashboard(request):
    if request.user.user_type != 'student':
        return redirect('/')
    return render(request, 'core/student.html')


@login_required
def staff_dashboard(request):
    if request.user.user_type != 'staff':
        return redirect('/')
    return render(request, 'core/staff.html')


@login_required
def hod_dashboard(request):
    if request.user.user_type != 'hod':
        return redirect('/')
    # Gather staff and student data to render in template
    staff_qs = User.objects.filter(user_type='staff')
    staff_list = []
    from .models import StaffProfile, StudentProfile, StudentMarks

    for s in staff_qs:
        dept = ''
        try:
            sp = s.staff_profile
            dept = sp.department or ''
        except Exception:
            dept = ''

        # Collect subjects for HOD view: prefer assigned_courses, fallback to single-role `role` field
        subj_list = []
        try:
            sp = s.staff_profile
            courses = sp.assigned_courses.all()
            if courses.exists():
                subj_list = [c.name for c in courses]
        except Exception:
            subj_list = []

        if not subj_list and getattr(s, 'role', None):
            SUBJECT_NAME_MAP = {
                'tamil': 'Tamil',
                'english': 'English',
                'maths': 'Maths',
                'science': 'Science',
                'social': 'Social',
            }
            subj_list = [SUBJECT_NAME_MAP.get(s.role, s.role)] if s.role else []

        staff_list.append({
            'id': s.id,
            'name': s.name,
            'role': dept or 'Staff',
            'email': s.email,
            'subjects': subj_list,
        })

    # Students with their marks and simple status
    students_qs = User.objects.filter(user_type='student')
    student_list = []

    for u in students_qs:
        try:
            profile, _ = StudentProfile.objects.get_or_create(user=u)
            marks, _ = StudentMarks.objects.get_or_create(student=profile)

            scores = [marks.tamil, marks.english, marks.maths, marks.science, marks.social]
            avg = int(sum(scores) / len(scores)) if scores else 0

            # derive status label
            if avg >= 85:
                status = 'Excellent'
                status_class = 'bg-green-100 text-success'
            elif avg >= 60:
                status = 'Good'
                status_class = 'bg-yellow-100 text-yellow-700'
            else:
                status = 'Review'
                status_class = 'bg-red-100 text-danger'

            student_list.append({
                'id': u.id,
                'name': u.name,
                'avg_mark': avg,
                'attendance': 'N/A',
                'status': status,
                'status_class': status_class,
            })
        except Exception:
            continue

    return render(request, 'core/hod.html', {
        'staff_list': staff_list,
        'student_list': student_list,
    })


@login_required
def admin_dashboard_page(request):
    """
    Render admin dashboard with unread notifications.
    """
    if not is_admin(request.user):
        return redirect('/')

    notifications = AdminNotification.objects.filter(
        is_read=False
    ).order_by('-created_at')

    return render(
        request,
        'core/admin.html',
        {'notifications': notifications}
    )


# =========================
# Admin APIs
# =========================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_users_list(request):
    if not is_admin(request.user):
        return Response({'error': 'Not authorized'}, status=403)

    users_qs = User.objects.all()
    users = []
    SUBJECT_NAME_MAP = {
        'tamil': 'Tamil',
        'english': 'English',
        'maths': 'Maths',
        'science': 'Science',
        'social': 'Social',
    }

    for u in users_qs:
        subj_list = []
        # Try to get subjects from StaffProfile.assigned_courses
        try:
            sp = u.staff_profile
            courses = sp.assigned_courses.all()
            if courses.exists():
                subj_list = [c.name for c in courses]
        except Exception:
            subj_list = []

        # If no courses, fall back to single-role subject on User.role
        if not subj_list and getattr(u, 'role', None):
            role_val = u.role
            subj_list = [SUBJECT_NAME_MAP.get(role_val, role_val)] if role_val else []

        users.append({
            'id': u.id,
            'name': u.name,
            'email': u.email,
            'phone': u.phone,
            'user_type': u.user_type,
            'register_id': u.register_id,
            'subjects': subj_list,
        })

    return Response({'users': users}, status=200)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_user(request):
    if not is_admin(request.user):
        return Response({'error': 'Not authorized'}, status=403)

    user_id = request.data.get('id')
    if not user_id:
        return Response({'error': 'User ID is required'}, status=400)

    try:
        user = User.objects.get(id=user_id)

        user.name = request.data.get('name', user.name)
        user.email = request.data.get('email', user.email)
        user.phone = request.data.get('phone', user.phone)
        user.user_type = request.data.get('user_type', user.user_type)

        user.save()

        # If subjects provided, and user is staff, update StaffProfile.assigned_courses
        subjects = request.data.get('subjects')
        if subjects is not None:
            try:
                # ensure StaffProfile exists for staff users
                if user.user_type == 'staff':
                    from .models import StaffProfile
                    sp, _ = StaffProfile.objects.get_or_create(user=user)
                    course_objs = []
                    # subjects expected like ['tamil','english'] or ['Tamil']
                    SUBJECT_NAME_MAP = {
                        'tamil': 'Tamil',
                        'english': 'English',
                        'maths': 'Maths',
                        'science': 'Science',
                        'social': 'Social',
                    }
                    for s in subjects:
                        name = SUBJECT_NAME_MAP.get(s.lower(), s)
                        # try to find existing course by name or code, otherwise create
                        course = Course.objects.filter(name__iexact=name).first()
                        if not course:
                            course = Course.objects.create(code=name[:8].upper(), name=name)
                        course_objs.append(course)

                    sp.assigned_courses.set(course_objs)
            except Exception:
                pass

        return Response({'message': 'User updated successfully'}, status=200)

    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=404)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def delete_user(request):
    if not is_admin(request.user):
        return Response({'error': 'Not authorized'}, status=403)

    user_id = request.data.get('id')
    if not user_id:
        return Response({'error': 'User ID is required'}, status=400)

    try:
        user = User.objects.get(id=user_id)
        user.delete()

        return Response({'message': 'User deleted successfully'}, status=200)

    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=404)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_user(request):
    """
    Create a user via admin panel.
    """
    if not is_admin(request.user):
        return Response({'error': 'Not authorized'}, status=403)

    data = request.data

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    user_type = data.get('user_type')
    phone = data.get('phone', '')

    if not all([name, email, password, user_type]):
        return Response(
            {'error': 'Name, email, password, and user type are required'},
            status=400
        )

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=400)

    user = User.objects.create_user(
        username=email,
        name=name,
        email=email,
        phone=phone,
        password=password,
        user_type=user_type
    )

    # If subjects provided during create and user_type is staff, create StaffProfile and assign courses
    subjects = data.get('subjects')
    if subjects and user_type == 'staff':
        try:
            from .models import StaffProfile
            sp, _ = StaffProfile.objects.get_or_create(user=user)
            course_objs = []
            SUBJECT_NAME_MAP = {
                'tamil': 'Tamil',
                'english': 'English',
                'maths': 'Maths',
                'science': 'Science',
                'social': 'Social',
            }
            for s in subjects:
                name = SUBJECT_NAME_MAP.get(s.lower(), s)
                course = Course.objects.filter(name__iexact=name).first()
                if not course:
                    course = Course.objects.create(code=name[:8].upper(), name=name)
                course_objs.append(course)
            sp.assigned_courses.set(course_objs)
        except Exception:
            pass

    AdminNotification.objects.create(
        message=f"Admin created user: {user.name} ({user.user_type})"
    )

    return Response({'message': 'User created successfully'}, status=201)


# =========================
# Public Signup API
# =========================
@api_view(['POST'])
def user_signup(request):
    """
    Normal user signup (default role: student).
    """
    data = request.data

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    phone = data.get('phone', '')

    if not all([name, email, password]):
        return Response({'error': 'All fields are required'}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=400)

    user = User.objects.create_user(
        username=email,
        name=name,
        email=email,
        phone=phone,
        password=password,
        user_type='student'
    )

    AdminNotification.objects.create(
        message=f"New student signed up: {user.name}"
    )

    return Response({'message': 'Registration successful'}, status=201)


# =========================
# Admin Notifications API
# =========================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_notifications_list(request):
    if not is_admin(request.user):
        return Response({'error': 'Not authorized'}, status=403)

    notifications = AdminNotification.objects.order_by('-created_at').values(
        'id', 'message', 'is_read', 'created_at'
    )

    return Response({'notifications': list(notifications)}, status=200)


# =========================
# RBAC APIs (Staff & Student)
# =========================

# --- Staff APIs ---
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def staff_student_list(request):
    """
    List all students with their active marks.
    """
    if request.user.user_type != 'staff':
        return Response({'error': 'Not authorized'}, status=403)

    students = User.objects.filter(user_type='student')
    data = []
    
    from .models import StudentMarks, StudentProfile

    for s in students:
        # Ensure profile exists
        profile, _ = StudentProfile.objects.get_or_create(user=s)
        # Ensure marks exist
        marks, _ = StudentMarks.objects.get_or_create(student=profile)
        
        data.append({
            'id': s.id,
            'name': s.name,
            'register_id': s.register_id,
            'email': s.email,
            'marks': {
                'tamil': marks.tamil,
                'english': marks.english,
                'maths': marks.maths,
                'science': marks.science,
                'social': marks.social,
            }
        })

    return Response({'students': data}, status=200)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_student_marks(request):
    """
    Update marks for a specific student.
    """
    if request.user.user_type != 'staff':
        return Response({'error': 'Not authorized'}, status=403)

    student_id = request.data.get('student_id')
    marks_data = request.data.get('marks', {})

    if not student_id:
        return Response({'error': 'Student ID required'}, status=400)

    try:
        from .models import StudentMarks, StudentProfile
        student_user = User.objects.get(id=student_id, user_type='student')
        profile = student_user.student_profile
        marks, _ = StudentMarks.objects.get_or_create(student=profile)

        marks.tamil = marks_data.get('tamil', marks.tamil)
        marks.english = marks_data.get('english', marks.english)
        marks.maths = marks_data.get('maths', marks.maths)
        marks.science = marks_data.get('science', marks.science)
        marks.social = marks_data.get('social', marks.social)
        marks.save()

        return Response({'message': 'Marks updated successfully'}, status=200)

    except User.DoesNotExist:
        return Response({'error': 'Student not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# --- Student APIs ---
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_profile_data(request):
    """
    Get own profile and marks.
    """
    if request.user.user_type != 'student':
        return Response({'error': 'Not authorized'}, status=403)

    user = request.user
    from .models import StudentMarks, StudentProfile
    
    profile, _ = StudentProfile.objects.get_or_create(user=user)
    marks, _ = StudentMarks.objects.get_or_create(student=profile)

    # Calculate GPA (Simple 4.0 scale)
    scores = [
        marks.tamil or 0, 
        marks.english or 0, 
        marks.maths or 0, 
        marks.science or 0, 
        marks.social or 0
    ]
    # Simple conversion: (Average Percentage / 25) ? No, typically (Total / 500) * 4 doesn't map well to US GPA.
    # Let's use a standard mapping:
    # 90-100: 4.0
    # 80-89: 3.0 ...
    # BUT, typically GPA is average of grade points.
    
    total_grade_points = 0
    subjects_count = 0
    
    for score in scores:
        if score is None: continue
        subjects_count += 1
        if score >= 90: gp = 4.0
        elif score >= 80: gp = 3.5
        elif score >= 70: gp = 3.0
        elif score >= 60: gp = 2.5
        elif score >= 50: gp = 2.0
        elif score >= 40: gp = 1.0 # Pass
        else: gp = 0.0
        total_grade_points += gp

    gpa = round(total_grade_points / subjects_count, 1) if subjects_count > 0 else 0.0

    return Response({
        'name': user.name,
        'register_id': user.register_id,
        'email': user.email,
        'gpa': gpa,
        'marks': {
            'tamil': marks.tamil,
            'english': marks.english,
            'maths': marks.maths,
            'science': marks.science,
            'social': marks.social,
        }
    }, status=200)


# --- HOD APIs ---
from django.db.models import Avg, Count
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def hod_stats(request):
    if request.user.user_type != 'hod':
        return Response({'error': 'Not authorized'}, status=403)

    total_students = User.objects.filter(user_type='student').count()
    total_staff = User.objects.filter(user_type='staff').count()
    # Calculate pass percentage: student passes if all subject marks >= 40
    from .models import StudentProfile, StudentMarks

    passing = 0
    examined = 0

    students = User.objects.filter(user_type='student')
    for s in students:
        try:
            profile = s.student_profile
            marks = profile.marks
            examined += 1
            if all([marks.tamil >= 40, marks.english >= 40, marks.maths >= 40, marks.science >= 40, marks.social >= 40]):
                passing += 1
        except Exception:
            # Skip students without marks/profile
            continue

    pass_percentage = int((passing / examined) * 100) if examined > 0 else 0

    return Response({
        'total_students': total_students,
        'total_staff': total_staff,
        'pass_percentage': pass_percentage,
    }, status=200)
