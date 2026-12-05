import json
from functools import wraps
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from core.throttling import redis_client


class ConflictError(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Dữ liệu đã bị thay đổi bởi người khác. Vui lòng tải lại trang."
    default_code = "conflict"


def idempotent_post(ttl: int = 600):
    """
    Chống double-click / retry tạo trùng dữ liệu khi client gửi header Idempotency-Key.
    Nếu không gửi header này thì chạy bình thường (tương thích Swagger/Thunder Client).
    """
    def decorator(func):
        @wraps(func)
        def wrapper(view_self, request, *args, **kwargs):
            idem_key = (request.headers.get("Idempotency-Key") or "").strip()
            if not idem_key:
                return func(view_self, request, *args, **kwargs)

            user_part = str(request.user.id) if request.user and request.user.is_authenticated else "anon"
            redis_key = f"hty_company:idempotency:{user_part}:{request.path}:{idem_key}"

            acquired = redis_client.set(
                redis_key,
                json.dumps({"state": "processing"}),
                nx=True,
                ex=120,
            )

            if not acquired:
                raw = redis_client.get(redis_key)
                if raw:
                    cached = json.loads(raw)
                    if cached.get("state") == "processing":
                        return Response(
                            {"detail": "Yêu cầu đang được xử lý, vui lòng không bấm lặp lại."},
                            status=status.HTTP_409_CONFLICT,
                        )
                    if cached.get("state") == "done":
                        return Response(cached["data"], status=cached["status_code"])

            try:
                response = func(view_self, request, *args, **kwargs)
            except Exception:
                redis_client.delete(redis_key)
                raise

            if 200 <= response.status_code < 300:
                redis_client.setex(
                    redis_key,
                    ttl,
                    json.dumps(
                        {"state": "done", "status_code": response.status_code, "data": response.data},
                        default=str,
                    ),
                )
            else:
                # Lỗi validate (400/403...) -> xóa key để user sửa lại form và gửi lại được
                redis_client.delete(redis_key)

            return response

        return wrapper
    return decorator