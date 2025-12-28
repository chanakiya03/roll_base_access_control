from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User
@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ('username','name','register_id','email','user_type','is_active')
    readonly_fields = ('register_id',)
    fieldsets = (
        (None, {'fields': ('username','password')}),
        ('Personal', {'fields': ('name','email','phone')}),
        ('Registration', {'fields': ('register_id','user_type')}),
        ('Permissions', {'fields': ('is_active','is_staff','is_superuser','groups','user_permissions')}),
    )