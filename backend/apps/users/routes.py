from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.users.controllers.auth_controller import (
    RegisterController,
    LoginController,
    RefreshTokenController,
    LogoutController,
    MeController,
)
from apps.users.controllers.user_controller import UserController

router = DefaultRouter(trailing_slash=False)
router.register("users", UserController, basename="user")

urlpatterns = [
    path("auth/register", RegisterController.as_view(), name="auth-register"),
    path("auth/login", LoginController.as_view(), name="auth-login"),
    path("auth/refresh_token", RefreshTokenController.as_view(), name="auth-refresh-token"),
    path("auth/logout", LogoutController.as_view(), name="auth-logout"),
    path("auth/me", MeController.as_view(), name="auth-me"),
    path("", include(router.urls)),
]