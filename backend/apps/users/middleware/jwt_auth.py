from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from apps.users.services.redis_token_service import RedisTokenService


class RedisJWTAuthentication(JWTAuthentication):
    def get_validated_token(self, raw_token):
        validated_token = super().get_validated_token(raw_token)
        jti = validated_token.get("jti")
        if jti and RedisTokenService.is_access_token_blacklisted(jti):
            raise InvalidToken("This token has been blacklisted.")
        return validated_token