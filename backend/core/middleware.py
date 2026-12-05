import contextvars
import logging
import uuid

_request_id_ctx = contextvars.ContextVar("request_id", default="-")


def get_request_id() -> str:
    return _request_id_ctx.get()


class RequestIDLogFilter(logging.Filter):
    def filter(self, record):
        record.request_id = get_request_id()
        return True

class HeadRequestMiddleware:
    """
    Xóa body bytes cho request HEAD và response 204/304 để tuân thủ tuyệt đối
    chuẩn RFC 9110, triệt tiêu hoàn toàn cảnh báo của Gunicorn.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Với request HEAD: giữ nguyên Content-Length nhưng xóa sạch body bytes
        if request.method == "HEAD":
            if "Content-Length" not in response and hasattr(response, "content") and response.content:
                response["Content-Length"] = str(len(response.content))

            if getattr(response, "streaming", False):
                response.streaming_content = []
            else:
                response.content = b""

        # Với status 204 No Content hoặc 304 Not Modified
        elif response.status_code in (204, 304):
            if getattr(response, "streaming", False):
                response.streaming_content = []
            else:
                response.content = b""

        return response
    
class RequestIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        req_id = (request.headers.get("X-Request-ID") or "").strip()[:32] or uuid.uuid4().hex[:12]
        token = _request_id_ctx.set(req_id)
        request.request_id = req_id
        try:
            response = self.get_response(request)
            response["X-Request-ID"] = req_id
            return response
        finally:
            _request_id_ctx.reset(token)


class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if "Content-Security-Policy" not in response:
            if request.path in ("/api/v1/docs", "/api/v1/redoc"):
                response["Content-Security-Policy"] = (
                    "default-src 'self'; "
                    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                    "img-src 'self' data: https://cdn.jsdelivr.net; "
                    "font-src 'self' data: https://cdn.jsdelivr.net; "
                    "frame-ancestors 'none';"
                )
            else:
                response["Content-Security-Policy"] = (
                    "default-src 'none'; "
                    "frame-ancestors 'none'; "
                    "base-uri 'none'; "
                    "form-action 'none';"
                )

        return response