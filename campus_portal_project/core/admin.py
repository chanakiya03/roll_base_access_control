from django.contrib import admin
from .models import Role, Permission, UserRole, Course, StudentProfile, StaffProfile, Enrollment
admin.site.register(Role)
admin.site.register(Permission)
admin.site.register(UserRole)
admin.site.register(Course)
admin.site.register(StudentProfile)
admin.site.register(StaffProfile)
admin.site.register(Enrollment)
