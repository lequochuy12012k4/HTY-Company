<<<<<<< HEAD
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


=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if "Content-Security-Policy" not in response:
            if request.path in ("/api/docs", "/api/redoc"):
<<<<<<< HEAD
=======
                # Swagger UI / ReDoc của drf-spectacular dùng CDN jsdelivr + inline init script
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
                response["Content-Security-Policy"] = (
                    "default-src 'self'; "
                    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                    "img-src 'self' data: https://cdn.jsdelivr.net; "
                    "font-src 'self' data: https://cdn.jsdelivr.net; "
                    "frame-ancestors 'none';"
                )
            else:
<<<<<<< HEAD
=======
                # Toàn bộ JSON API & File Download khóa chặt tối đa
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
                response["Content-Security-Policy"] = (
                    "default-src 'none'; "
                    "frame-ancestors 'none'; "
                    "base-uri 'none'; "
                    "form-action 'none';"
                )

        return response