from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from .redis_token_service import RedisTokenService

User = get_user_model()


class CustomRefreshToken(RefreshToken):
    @classmethod
    def for_user(cls, user):
        token = super().for_user(user)
        token["role"] = user.role
        token["username"] = user.username
        token["department"] = user.department
        return token


class AuthService:
    @staticmethod
    @transaction.atomic
    def register(serializer, meta=None):
        user = serializer.save()
        AuditService.log(
            action=AuditLog.Action.REGISTER,
            resource_type="User",
            resource_id=user.id,
            actor=user,
            actor_username=user.username,
            details={"email": user.email, "department": user.department, "division": user.division},
            meta=meta,
        )
        return user

    @staticmethod
    def login(username: str, password: str, meta=None):
        user = authenticate(username=username, password=password)
        if not user:
            AuditService.log(
                action=AuditLog.Action.LOGIN_FAILED,
                resource_type="Auth",
                actor_username=username,
                details={"reason": "Sai tên người dùng hoặc mật khẩu"},
                meta=meta,
            )
            raise AuthenticationFailed("Sai tên người dùng hoặc mật khẩu.")

        if not user.is_active:
            AuditService.log(
                action=AuditLog.Action.LOGIN_FAILED,
                resource_type="Auth",
                resource_id=user.id,
                actor_username=user.username,
                details={"reason": "Tài khoản đã bị khóa"},
                meta=meta,
            )
            raise AuthenticationFailed("Tài khoản đã bị khóa.")

        with transaction.atomic():
            refresh = CustomRefreshToken.for_user(user)
            raw_refresh = str(refresh)
            AuditService.log(
                action=AuditLog.Action.LOGIN,
                resource_type="Auth",
                resource_id=user.id,
                actor=user,
                meta=meta,
            )
            transaction.on_commit(
                lambda: RedisTokenService.save_refresh_token(
                    user.id, refresh["jti"], refresh["exp"], raw_refresh
                )
            )

        return {
            "accessToken": str(refresh.access_token),
            "refreshToken": raw_refresh,
            "user": user,
        }

    @staticmethod
    def refresh_tokens(raw_refresh: str):
        try:
            old_refresh = RefreshToken(raw_refresh)
            user_id = old_refresh["user_id"]
            old_jti = old_refresh["jti"]

            if not RedisTokenService.is_refresh_token_valid(user_id, old_jti, raw_refresh):
                raise AuthenticationFailed("Refresh token không hợp lệ hoặc đã bị thu hồi.")

            RedisTokenService.revoke_refresh_token(user_id, old_jti)
            user = User.objects.get(id=user_id, is_active=True)

            new_refresh = CustomRefreshToken.for_user(user)
            raw_new_refresh = str(new_refresh)
            RedisTokenService.save_refresh_token(
                user.id, new_refresh["jti"], new_refresh["exp"], raw_new_refresh
            )

            return {
                "accessToken": str(new_refresh.access_token),
                "refreshToken": raw_new_refresh,
            }
        except (TokenError, User.DoesNotExist):
            raise AuthenticationFailed("Refresh token không hợp lệ.")

    @staticmethod
    def logout(user, access_token, raw_refresh: str = None, all_devices: bool = False, meta=None):
        refresh_jti = None
        if not all_devices:
            if not raw_refresh:
                raise ValidationError({"detail": "Thiếu refreshToken."})
            try:
                refresh = RefreshToken(raw_refresh)
            except TokenError:
                raise AuthenticationFailed("Refresh token không hợp lệ hoặc đã hết hạn.")

            if str(refresh["user_id"]) != str(user.id):
                raise AuthenticationFailed("Refresh token không thuộc về người dùng này.")

            if not RedisTokenService.is_refresh_token_valid(user.id, refresh["jti"], raw_refresh):
                raise AuthenticationFailed("Refresh token không hợp lệ hoặc đã đăng xuất trước đó.")

            refresh_jti = refresh["jti"]

        with transaction.atomic():
            AuditService.log(
                action=AuditLog.Action.LOGOUT,
                resource_type="Auth",
                resource_id=user.id,
                actor=user,
                details={"all_devices": all_devices},
                meta=meta,
            )

            def _after_commit():
                if all_devices:
                    RedisTokenService.revoke_all_user_sessions(user.id)
                elif refresh_jti:
                    RedisTokenService.revoke_refresh_token(user.id, refresh_jti)

                if access_token:
                    RedisTokenService.blacklist_access_token(
                        access_token["jti"], access_token["exp"]
                    )

            transaction.on_commit(_after_commit)