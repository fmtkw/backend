from django.urls import path

from apps.accounts.api.views import MeView, ThrottledTokenObtainPairView, ThrottledTokenRefreshView

urlpatterns = [
    path("login/", ThrottledTokenObtainPairView.as_view(), name="auth-login"),
    path("refresh/", ThrottledTokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
]
