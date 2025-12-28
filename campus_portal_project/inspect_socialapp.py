import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_portal.settings')
django.setup()

from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site

print("--- Sites ---")
for s in Site.objects.all():
    print(f"ID: {s.id}, Domain: {s.domain}, Name: {s.name}")

print("\n--- SocialApps ---")
apps = SocialApp.objects.all()
if not apps.exists():
    print("No SocialApps found.")
else:
    for app in apps:
        print(f"ID: {app.id}, Provider: {app.provider}, Name: {app.name}, Client ID: {app.client_id}")
