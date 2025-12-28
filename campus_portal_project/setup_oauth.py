import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_portal.settings')
django.setup()

from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp

def setup_oauth():
    print("="*50)
    print("GOOGLE OAUTH AUTO-CONFIGURATION")
    print("="*50)
    print("\nTo fix the 401 Error, we need your Google Credentials.")
    print("If you don't have them, get them from: https://console.cloud.google.com/apis/credentials")
    
    print("\n[INPUT REQUIRED]")
    client_id = input("Enter Google Client ID: ").strip()
    secret = input("Enter Google Client Secret: ").strip()

    if not client_id or not secret:
        print("Error: Client ID and Secret cannot be empty.")
        return

    # 1. Configure Site
    print("\n1. Configuring 'Site' domain...")
    site, created = Site.objects.update_or_create(
        id=1,
        defaults={
            'domain': '127.0.0.1:8000',
            'name': 'Campus Portal Local'
        }
    )
    print(f"   -> Site configured: {site.domain}")

    # 2. Configure SocialApp
    print("\n2. Configuring 'Google SocialApp'...")
    app, created = SocialApp.objects.update_or_create(
        provider='google',
        defaults={
            'name': 'Google Auth',
            'client_id': client_id,
            'secret': secret,
        }
    )
    
    # 3. Link Site to App
    app.sites.add(site)
    print("   -> Credentials saved and linked to Site.")

    print("\n" + "="*50)
    print("SUCCESS! Google OAuth is now configured.")
    print("Restart your server if needed, then try logging in again.")
    print("="*50)

if __name__ == "__main__":
    setup_oauth()
