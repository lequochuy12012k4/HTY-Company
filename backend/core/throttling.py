import redis
from django.conf import settings
from rest_framework.throttling import BaseThrottle

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

class RedisRateThrottle(BaseThrottle):
    scope = "api"
    limit = 60    # Số request tối đa
    window = 60   # Trong khoảng thời gian (giây)

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            ident = f"user:{request.user.id}"
        else:
            ident = f"ip:{self.get_ident(request)}"
        return f"ratelimit:{self.scope}:{ident}"

    def allow_request(self, request, view):
        key = self.get_cache_key(request, view)
        pipe = redis_client.pipeline()
        pipe.incr(key)
        pipe.ttl(key)
        count, ttl = pipe.execute()

        if count == 1 or ttl == -1:
            redis_client.expire(key, self.window)
            ttl = self.window

        self.remaining_wait = max(1, ttl)
        return count <= self.limit

    def wait(self):
        return getattr(self, "remaining_wait", self.window)

class PublicShareRateThrottle(RedisRateThrottle):
    scope = "public_share"
    limit = 10
    window = 60

class LoginRateThrottle(RedisRateThrottle):
    scope = "login"
    limit = 5
    window = 60


class RegisterRateThrottle(RedisRateThrottle):
    scope = "register"
    limit = 5
    window = 300

    def get_cache_key(self, request, view):
        ip = self.get_ident(request)
        email = str(request.data.get("email", "")).strip().lower()
        if email:
            return f"hty_company:ratelimit:{self.scope}:ip:{ip}:email:{email}"
        return f"hty_company:ratelimit:{self.scope}:ip:{ip}"

class UploadRateThrottle(RedisRateThrottle):
    scope = "upload"
    limit = 10
    window = 60

class SearchRateThrottle(RedisRateThrottle):
    scope = "search"
    limit = 10
    window = 60