from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.dispatch import receiver
from allauth.account.signals import user_signed_up
import logging

logger = logging.getLogger("accounts")

@receiver(user_signed_up)
def log_user_signup(request, user, **kwargs):
    logger.info(f"New user signed up: {user.username} (ID: {getattr(user, 'register_id', 'N/A')})")

@receiver(user_logged_in)
def log_user_login(sender, user, request, **kwargs):
    logger.info(f"User logged in: {user.username} (ID: {getattr(user, 'register_id', 'N/A')})")

@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
    logger.warning(f"Login failed for: {credentials.get('username', 'Attributes unavailable')}")
