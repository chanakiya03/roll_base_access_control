import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_portal.settings')
django.setup()

from allauth.socialaccount.models import SocialApp

print("Cleaning up SocialApps...")
# Delete all google apps to rely on settings.py
deleted_count, _ = SocialApp.objects.filter(provider='google').delete()
print(f"Deleted {deleted_count} 'google' SocialApp records.")

# Verify
apps = SocialApp.objects.all()
print(f"Remaining SocialApps: {apps.count()}")
