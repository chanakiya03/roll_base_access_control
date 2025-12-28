from django.urls import path
from django.shortcuts import redirect
from .views import (
    login_view,
    signup_view,
    logout_view,
    login_page,
    signup_page,
    logout_page,
    verify_login_attempt,
    login_approval_status,
)

app_name = "accounts"

urlpatterns = [
    # =====================
    # ROOT → HOME PAGE
    # =====================
    path("", lambda request: redirect("/")),  # 🔥 go to home

    # =====================
    # API ENDPOINTS
    # =====================
    path("api/auth/login/", login_view, name="api_login"),
    path("api/auth/signup/", signup_view, name="api_signup"),
    path("api/auth/verify/<str:token>/<str:action>/", verify_login_attempt, name="verify_login"),
    path("api/auth/status/<str:token>/", login_approval_status, name="login_status"),
    path("logout/", logout_view, name="logout"),

    # =====================
    # PAGE VIEWS
    # =====================
    path("login/", login_page, name="login_page"),
    path("signup/", signup_page, name="signup_page"),
    path("logout-page/", logout_page, name="logout_page"),
]
