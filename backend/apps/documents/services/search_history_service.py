import time
from core.throttling import redis_client


class SearchHistoryService:
    PREFIX = "hty_company:search_history"
    MAX_ITEMS = 15
    TTL_SECONDS = 30 * 24 * 3600  # 30 ngày

    @classmethod
    def _key(cls, user_id) -> str:
        return f"{cls.PREFIX}:{user_id}"

    @classmethod
    def record_search(cls, user_id, query: str):
        q = (query or "").strip()
        if not q:
            return
        key = cls._key(user_id)
        pipe = redis_client.pipeline()
        pipe.zadd(key, {q: time.time()})
        pipe.zremrangebyrank(key, 0, -(cls.MAX_ITEMS + 1))
        pipe.expire(key, cls.TTL_SECONDS)
        pipe.execute()

    @classmethod
    def get_history(cls, user_id, limit: int = 10) -> list[str]:
        return redis_client.zrevrange(cls._key(user_id), 0, limit - 1)

    @classmethod
    def delete_item(cls, user_id, query: str):
        redis_client.zrem(cls._key(user_id), query.strip())

    @classmethod
    def clear_history(cls, user_id):
        redis_client.delete(cls._key(user_id))