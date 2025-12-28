from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about_page, name='about'),
    path('admissions/', views.admissions_page, name='admissions'),
    path('academics/', views.academics_page, name='academics'),
    path('departments/', views.departments_page, name='departments'),
    path('campus/', views.campus_page, name='campus'),
    path('contact/', views.contact_page, name='contact'),

    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('admin/dashboard/', views.admin_dashboard_page, name='admin_dashboard_page'),
    path('hod/dashboard/', views.hod_dashboard, name='hod_dashboard'),

    # 🔐 Admin APIs
    path('admin/users/', views.admin_users_list, name='admin_users_list'),
    path('admin/users/update/', views.update_user, name='update_user'),
    path('admin/users/delete/', views.delete_user, name='delete_user'),
    path('admin/users/create/', views.create_user, name='create_user'),

    # 🔔 Admin Notifications API
    path('admin/notifications/', views.admin_notifications_list, name='admin_notifications_list'),

    # 🎓 RBAC APIs
    path('api/staff/students/', views.staff_student_list, name='staff_student_list'),
    path('api/staff/marks/update/', views.update_student_marks, name='update_student_marks'),
    path('api/student/profile/', views.my_profile_data, name='my_profile_data'),
    path('api/hod/stats/', views.hod_stats, name='hod_stats'),
]
