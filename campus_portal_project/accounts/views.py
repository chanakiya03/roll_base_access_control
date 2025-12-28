from rest_framework.decorators import api_view, permission_classes, throttle_classes
from .throttles import LoginThrottle
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import login as django_login, logout
from django.shortcuts import render, redirect
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken
import logging
from django.core.mail import send_mail
from django.conf import settings
from .models import LoginAttempt

logger = logging.getLogger("accounts")


# =====================
# JWT Helper
# =====================
def tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


# =====================
# SIGNUP API
# =====================
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginThrottle])
def signup_view(request):
    from .serializers import SignupSerializer

    serializer = SignupSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {"status": "error", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = serializer.save()
    # Log signup activity to the accounts logger (also captured by activity_file)
    try:
        logger.info(
            f"New user signed up: {user.username} (ID: {getattr(user, 'register_id', 'N/A')}) "
            f"IP: {request.META.get('REMOTE_ADDR')} UA: {request.META.get('HTTP_USER_AGENT', '')}"
        )
    except Exception:
        logger.exception("Failed to log user signup")
    tokens = tokens_for_user(user)
    print ("hdvhv",tokens)

    return Response(
        {
            "status": "success",
            "register_id": user.register_id,
            "user_type": user.user_type,
            "tokens": tokens_for_user(user),
            
        },
        status=status.HTTP_201_CREATED
    )


# =====================
# LOGIN API
# =====================
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginThrottle])
def login_view(request):
    from .serializers import LoginSerializer

    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {"status": "error", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = serializer.validated_data["user"]

    user = serializer.validated_data["user"]

    # ==========================
    # SECURITY NOTIFICATION FLOW
    # ==========================
    # 1. Create Login Attempt
    attempt = LoginAttempt.objects.create(
        user=user,
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )

    # 2. Generate Links
    approve_url = request.build_absolute_uri(reverse('accounts:verify_login', args=[attempt.token, 'approve']))
    block_url = request.build_absolute_uri(reverse('accounts:verify_login', args=[attempt.token, 'block']))

    # 3. Send Email
    subject = f"Login Attempt for {user.username}"
    message = f"""
    A new login request was detected.
    
    IP: {attempt.ip_address}
    Time: {attempt.timestamp}

    Is this you?
    
    YES, IT'S ME (Approve):
    {approve_url}

    NO, BLOCK IT:
    {block_url}
    """
    
    try:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)
    except Exception as e:
        logger.error(f"Failed to send login email: {e}")

    # 4. Return Pending Status
    return Response(
        {
            "status": "pending",
            "message": "Approval required. Check your email.",
            "pending_token": str(attempt.token)
        },
        status=status.HTTP_202_ACCEPTED
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def verify_login_attempt(request, token, action):
    try:
        attempt = LoginAttempt.objects.get(token=token)
    except LoginAttempt.DoesNotExist:
        return Response({"error": "Invalid token"}, status=404)

    if attempt.is_expired():
        return Response({"error": "Request expired"}, status=400)

    if action == 'approve':
        attempt.is_approved = True
        attempt.save()
        return Response({"message": "Login approved! You can now proceed on your device."})
    
    elif action == 'block':
        attempt.is_blocked = True
        attempt.save()
        # Optional: Trigger password reset, lock account, etc.
        return Response({"message": "Login blocked. We recommend resetting your password."})

    return Response({"error": "Invalid action"}, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def login_approval_status(request, token):
    try:
        attempt = LoginAttempt.objects.get(token=token)
    except LoginAttempt.DoesNotExist:
        return Response({"status": "invalid"}, status=404)

    if attempt.is_blocked:
        return Response({"status": "blocked"})
    
    if attempt.is_approved:
        # Perform actual login logic here and return tokens
        user = attempt.user
        if not hasattr(user, 'backend'):
            user.backend = 'django.contrib.auth.backends.ModelBackend'
        django_login(request, user)

        redirect_map = {
            "student": reverse("core:student_dashboard"),
            "staff": reverse("core:staff_dashboard"),
            "admin": reverse("core:admin_dashboard_page"),
            "hod": reverse("core:hod_dashboard"),
        }
        
        return Response({
            "status": "approved",
            "redirect_to": redirect_map.get(user.user_type, "/"),
            "tokens": tokens_for_user(user)
        })

    if attempt.is_expired():
        return Response({"status": "expired"})

    return Response({"status": "pending"})


# =====================
# LOGOUT API
# =====================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    logout(request)
    return Response({"status": "success"}, status=status.HTTP_200_OK)


# =====================
# TEMPLATE VIEWS
# =====================
def login_page(request):
    if request.user.is_authenticated:
        return redirect("/")
    return render(request, "accounts/login.html")


def signup_page(request):
    if request.user.is_authenticated:
        return redirect("/")
    return render(request, "accounts/signup.html")


def logout_page(request):
    logout(request)
    return redirect("/accounts/login/")
