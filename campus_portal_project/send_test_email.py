import os
import django
from django.conf import settings
from django.core.mail import send_mail

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_portal.settings')
django.setup()

def test_email():
    print("-------------------------------------------------------------")
    print(f"Testing Email Configuration...")
    print(f"HOST: {settings.EMAIL_HOST}")
    print(f"PORT: {settings.EMAIL_PORT}")
    print(f"USER: {settings.EMAIL_HOST_USER}")
    print("-------------------------------------------------------------")

    try:
        send_mail(
            subject="Test Email from Campus Portal",
            message="If you received this, your email configuration is correct!",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER], # Sending to self
            fail_silently=False
        )
        print("✅ SUCCESS: Email sent successfully!")
        print("Please check your inbox (and spam folder).")
    except Exception as e:
        print("❌ FAILED: Could not send email.")
        print(f"Error Details: {e}")
        print("\nPossible Causes:")
        print("1. Incorrect App Password (did you replace the placeholder?).")
        print("2. 2-Step Verification not enabled on Google Account.")
        print("3. Firewall blocking port 587.")
    print("-------------------------------------------------------------")

if __name__ == "__main__":
    test_email()
