
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),  # Django admin

    # Core app URLs
    path('core/', include('core.urls')),

    # OAuth2 & Social Auth
    path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('auth/', include('allauth.urls')),

    # Accounts URLs
    path('accounts/', include('accounts.urls')),

    # Redirect root URL '/' to core home
    path('', lambda request: redirect('core:home')),
]
