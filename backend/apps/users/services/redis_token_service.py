import hashlib
import hmac
import time
import redis
from django.conf import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


class RedisTokenService:
    REFRESH_PREFIX = "auth:refresh"
    BLACKLIST_PREFIX = "auth:blacklist"

    @staticmethod
    def hash_token(raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    @classmethod
    def save_refresh_token(cls, user_id, jti: str, exp_timestamp: int, raw_refresh: str):
        """Lưu mã hash SHA-256 của refreshToken vào Redis với TTL bằng hạn token"""
        ttl = max(1, int(exp_timestamp - time.time()))
        key = f"{cls.REFRESH_PREFIX}:{user_id}:{jti}"
        token_hash = cls.hash_token(raw_refresh)
        redis_client.setex(key, ttl, token_hash)

    @classmethod
    def is_refresh_token_valid(cls, user_id, jti: str, raw_refresh: str) -> bool:
        """Kiểm tra key còn tồn tại trên Redis VÀ khớp mã hash"""
        key = f"{cls.REFRESH_PREFIX}:{user_id}:{jti}"
        stored_hash = redis_client.get(key)
        if not stored_hash:
            return False
        incoming_hash = cls.hash_token(raw_refresh)
        return hmac.compare_digest(stored_hash, incoming_hash)

    @classmethod
    def revoke_refresh_token(cls, user_id, jti: str):
        """Xóa refreshToken khỏi Redis khi logout hoặc refresh rotation"""
        key = f"{cls.REFRESH_PREFIX}:{user_id}:{jti}"
        redis_client.delete(key)

    @classmethod
    def revoke_all_user_sessions(cls, user_id):
        pattern = f"{cls.REFRESH_PREFIX}:{user_id}:*"
        keys = list(redis_client.scan_iter(match=pattern))
        if keys:
            redis_client.delete(*keys)

    @classmethod
    def blacklist_access_token(cls, jti: str, exp_timestamp: int):
        ttl = int(exp_timestamp - time.time())
        if ttl > 0:
            key = f"{cls.BLACKLIST_PREFIX}:{jti}"
            redis_client.setex(key, ttl, "revoked")

    @classmethod
    def is_access_token_blacklisted(cls, jti: str) -> bool:
        key = f"{cls.BLACKLIST_PREFIX}:{jti}"
        return redis_client.exists(key) == 1