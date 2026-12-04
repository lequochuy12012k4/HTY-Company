def get_client_meta(request) -> dict:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    ip = x_forwarded_for.split(",")[0].strip() if x_forwarded_for else request.META.get("REMOTE_ADDR")
    return {
        "ip_address": ip,
        "user_agent": request.META.get("HTTP_USER_AGENT", "")[:255],
    }


def get_page_params(request, default_size=10, max_size=100):
    try:
        page = max(1, int(request.query_params.get("page", 1)))
    except ValueError:
        page = 1
    try:
        page_size = min(max_size, max(1, int(request.query_params.get("page_size", default_size))))
    except ValueError:
        page_size = default_size
    return page, page_size