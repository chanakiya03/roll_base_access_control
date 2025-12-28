from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

USER_TYPE_CHOICES = (
    ('student', 'Student'),
    ('staff', 'Staff'),
    ('admin', 'Admin'),
    ('hod', 'HOD'),
)

SUBJECT_CHOICES = (
    ('tamil', 'Tamil'),
    ('english', 'English'),
    ('maths', 'Maths'),
    ('science', 'Science'),
    ('social', 'Social'),
)

def generate_register_id():
    return f"RID{uuid.uuid4().hex[:8].upper()}"

class User(AbstractUser):
    username = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=30, blank=True, null=True, unique=True)
    email = models.EmailField(unique=True)
    user_type = models.CharField(max_length=30, choices=USER_TYPE_CHOICES, default='student')
    role = models.CharField(max_length=20, choices=SUBJECT_CHOICES, blank=True, null=True)
    register_id = models.CharField(max_length=32, unique=True, editable=False)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email", "name"]

    def save(self, *args, **kwargs):
        if not self.register_id:
            from django.contrib.auth import get_user_model
            UserModel = get_user_model()
            new_id = generate_register_id()
            while UserModel.objects.filter(register_id=new_id).exists():
                new_id = generate_register_id()
            self.register_id = new_id
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.register_id})"


class LoginAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    is_approved = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)

    def is_expired(self):
        from django.conf import settings
        from django.utils import timezone
        expiry = getattr(settings, 'LOGIN_APPROVAL_EXPIRY', 300)
        return timezone.now() > self.timestamp + timezone.timedelta(seconds=expiry)

    def __str__(self):
        return f"LoginAttempt({self.user.username}, {self.ip_address})"
