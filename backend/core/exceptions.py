import math
from rest_framework.exceptions import Throttled
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None and isinstance(exc, Throttled):
        wait_seconds = math.ceil(exc.wait) if exc.wait else 60
        response.data = {
            "detail": f"Bạn thao tác quá nhanh! Vui lòng thử lại sau {wait_seconds} giây.",
            "retry_after": wait_seconds,
        }

    return response