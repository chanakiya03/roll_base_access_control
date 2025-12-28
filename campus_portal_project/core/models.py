from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

# -----------------------------
# Permissions & Roles
# -----------------------------
class Permission(models.Model):
    codename = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.codename


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(Permission, related_name='roles', blank=True)

    def __str__(self):
        return self.name


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')

    class Meta:
        unique_together = ('user', 'role')

    def __str__(self):
        return f"{self.user.username} -> {self.role.name}"


# -----------------------------
# Academic Models
# -----------------------------
class Course(models.Model):
    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    credits = models.PositiveSmallIntegerField(default=3)

    def __str__(self):
        return f"{self.code} - {self.name}"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_no = models.CharField(max_length=50, blank=True, null=True)
    grade = models.CharField(max_length=50, blank=True, null=True)
    courses = models.ManyToManyField(Course, through='Enrollment', related_name='students', blank=True)

    def __str__(self):
        return f"StudentProfile({self.user.username})"


class StaffProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    staff_id = models.CharField(max_length=50, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    assigned_courses = models.ManyToManyField(Course, blank=True, related_name='staff')

    def __str__(self):
        return f"StaffProfile({self.user.username})"


class Enrollment(models.Model):
    STATUS_CHOICES = (
        ('requested', 'requested'),
        ('approved', 'approved'),
        ('rejected', 'rejected')
    )
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_on = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    grade = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.user.username} -> {self.course.code} ({self.status})"


# -----------------------------
# Admin Notifications
# -----------------------------
class AdminNotification(models.Model):
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification({self.message[:20]}...)"


# -----------------------------
# RBAC Models (Marks & Approvals)
# -----------------------------
class StudentMarks(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE, related_name='marks')
    tamil = models.PositiveIntegerField(default=0)
    english = models.PositiveIntegerField(default=0)
    maths = models.PositiveIntegerField(default=0)
    science = models.PositiveIntegerField(default=0)
    social = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Marks for {self.student.user.username}"


class HODAction(models.Model):
    ACTION_CHOICES = (
        ('approve_marks', 'Approve Marks'),
        ('modify_schedule', 'Modify Schedule'),
    )
    action_type = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action_type} - {self.is_approved}"
