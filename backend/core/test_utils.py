import fnmatch
import shutil
import tempfile
import time
from contextlib import ExitStack
from unittest.mock import patch
from django.test import override_settings


class FakeRedis:
    """Giả lập Redis in-memory cho Unit/Integration Tests"""

    def __init__(self):
        self.store = {}
        self.expires = {}
        self.zsets = {}

    def _cleanup_if_expired(self, key):
        exp = self.expires.get(key)
        if exp is not None and time.time() >= exp:
            self.store.pop(key, None)
            self.zsets.pop(key, None)
            self.expires.pop(key, None)

    def get(self, key):
        self._cleanup_if_expired(key)
        return self.store.get(key)

    def set(self, key, value, nx=False, ex=None):
        self._cleanup_if_expired(key)
        if nx and (key in self.store or key in self.zsets):
            return False
        self.store[key] = str(value)
        if ex is not None:
            self.expires[key] = time.time() + int(ex)
        return True

    def setex(self, key, ttl, value):
        self.store[key] = str(value)
        self.expires[key] = time.time() + int(ttl)
        return True

    def delete(self, *keys):
        removed = 0
        for k in keys:
            if k in self.store or k in self.zsets:
                removed += 1
            self.store.pop(k, None)
            self.zsets.pop(k, None)
            self.expires.pop(k, None)
        return removed

    def exists(self, key):
        self._cleanup_if_expired(key)
        return 1 if (key in self.store or key in self.zsets) else 0

    def incr(self, key):
        self._cleanup_if_expired(key)
        val = int(self.store.get(key, 0)) + 1
        self.store[key] = str(val)
        return val

    def ttl(self, key):
        self._cleanup_if_expired(key)
        if key not in self.store and key not in self.zsets:
            return -2
        exp = self.expires.get(key)
        if exp is None:
            return -1
        return max(0, int(exp - time.time()))

    def expire(self, key, seconds):
        if key in self.store or key in self.zsets:
            self.expires[key] = time.time() + int(seconds)
            return True
        return False

    def scan_iter(self, match="*"):
        all_keys = list(set(self.store.keys()) | set(self.zsets.keys()))
        for k in all_keys:
            self._cleanup_if_expired(k)
            if (k in self.store or k in self.zsets) and fnmatch.fnmatchcase(k, match):
                yield k

    def zadd(self, key, mapping):
        z = self.zsets.setdefault(key, {})
        for member, score in mapping.items():
            z[member] = float(score)

    def zremrangebyrank(self, key, start, stop):
        z = self.zsets.get(key, {})
        if not z:
            return 0
        ordered = [k for k, _ in sorted(z.items(), key=lambda x: x[1])]
        n = len(ordered)
        s = n + start if start < 0 else start
        e = n + stop if stop < 0 else stop
        to_remove = ordered[max(0, s) : e + 1]
        for m in to_remove:
            z.pop(m, None)
        return len(to_remove)

    def zrevrange(self, key, start, stop):
        z = self.zsets.get(key, {})
        ordered = [k for k, _ in sorted(z.items(), key=lambda x: x[1], reverse=True)]
        return ordered[start : stop + 1 if stop >= 0 else None]

    def zrem(self, key, member):
        return 1 if self.zsets.get(key, {}).pop(member, None) is not None else 0

    def ping(self):
        return True

    def pipeline(self):
        return _FakePipeline(self)


class _FakePipeline:
    def __init__(self, redis_inst):
        self.redis = redis_inst
        self.cmds = []

    def __getattr__(self, name):
        def _method(*args, **kwargs):
            self.cmds.append((name, args, kwargs))
            return self
        return _method

    def execute(self):
        return [getattr(self.redis, name)(*args, **kwargs) for name, args, kwargs in self.cmds]


def patch_all_redis(fake_redis=None):
    fake = fake_redis or FakeRedis()
    stack = ExitStack()
    targets = [
        "apps.users.services.redis_token_service.redis_client",
        "core.throttling.redis_client",
        "core.cache.redis_client",
        "core.idempotency.redis_client",
    ]
    for target in targets:
        stack.enter_context(patch(target, fake))
    return stack, fake


class IsolatedMediaMixin:
    """Cô lập thư mục media tạm và tắt S3 khi chạy test"""

    def setUp(self):
        super().setUp()
        self._temp_media_dir = tempfile.mkdtemp()
        self._storage_override = override_settings(
            MEDIA_ROOT=self._temp_media_dir,
            TURNSTILE_SECRET_KEY="",
            STORAGES={
                "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
                "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
            },
        )
        self._storage_override.enable()

    def tearDown(self):
        self._storage_override.disable()
        shutil.rmtree(self._temp_media_dir, ignore_errors=True)
        super().tearDown()