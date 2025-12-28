from django.core.management.base import BaseCommand
from core.models import Permission, Role
from django.contrib.auth import get_user_model
class Command(BaseCommand):
    help = 'Seed RBAC permissions and roles and create an admin user'
    def handle(self, *args, **options):
        perms = [('view_courses','Can view courses'),('manage_course','Can create/update/delete courses'),('view_students','Can view student profiles'),('manage_enrollment','Can approve/reject enrollments'),('manage_users','Can manage users'),('manage_roles','Can manage roles & permissions'),('approve_workflow','Can approve workflows'),('view_student_fees','Can view student fees'),('view_staff_salary','Can view staff salary'),]
        for codename, name in perms:
            Permission.objects.get_or_create(codename=codename, name=name)
        roles = {'student': ['view_courses'], 'staff': ['view_students','manage_course','manage_enrollment','view_courses'], 'admin': ['manage_users','manage_roles','view_courses','manage_course','view_students'], 'hod': ['approve_workflow','view_student_fees','view_staff_salary','view_students'],}
        for rname, pcodes in roles.items():
            role, _ = Role.objects.get_or_create(name=rname, description=f'{rname} role')
            role.permissions.clear()
            for code in pcodes:
                try:
                    perm = Permission.objects.get(codename=code)
                    role.permissions.add(perm)
                except Permission.DoesNotExist:
                    pass
            role.save()
        UserModel = get_user_model()
        if not UserModel.objects.filter(username='admin').exists():
            UserModel.objects.create_superuser('admin', 'admin@example.com', 'adminpass123')
            self.stdout.write(self.style.SUCCESS('Created admin user: admin / adminpass123'))
        else:
            self.stdout.write('Admin user exists')