import json
import logging
from core.throttling import redis_client

logger = logging.getLogger(__name__)


class CacheService:
    PREFIX = "hty_company:cache"

    @classmethod
    def _key(cls, name: str) -> str:
        return f"{cls.PREFIX}:{name}"

    @classmethod
    def get(cls, name: str):
        try:
            raw = redis_client.get(cls._key(name))
            return json.loads(raw) if raw is not None else None
        except Exception as e:
            logger.warning(f"Cache get error ({name}): {e}")
            return None

    @classmethod
    def set(cls, name: str, value, ttl: int = 300):
        try:
            redis_client.setex(cls._key(name), ttl, json.dumps(value, default=str))
        except Exception as e:
            logger.warning(f"Cache set error ({name}): {e}")

    @classmethod
    def delete(cls, name: str):
        try:
            redis_client.delete(cls._key(name))
        except Exception as e:
            logger.warning(f"Cache delete error ({name}): {e}")