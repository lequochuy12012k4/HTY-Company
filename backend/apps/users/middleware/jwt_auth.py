from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from apps.users.services.redis_token_service import RedisTokenService


class RedisJWTAuthentication(JWTAuthentication):
    def get_validated_token(self, raw_token):
        validated_token = super().get_validated_token(raw_token)
        jti = validated_token.get("jti")
        if jti and RedisTokenService.is_access_token_blacklisted(jti):
            raise InvalidToken("Token đã bị vô hiệu hóa hoặc người dùng đã đăng xuất.")
        return validated_token


class RedisJWTScheme(OpenApiAuthenticationExtension):
    target_class = "apps.users.middleware.jwt_auth.RedisJWTAuthentication"
    name = "BearerAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Dán Access Token lấy từ API /api/v1//auth/login",
        }