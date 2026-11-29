import math
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


def build_pagination_meta(current_page: int, page_size: int, total_items: int) -> dict:
    total_pages = math.ceil(total_items / page_size) if page_size > 0 else 1
    return {
        "current_page": current_page,
        "page_size": page_size,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_next": current_page < total_pages,
        "has_previous": current_page > 1,
    }


class StandardResultsPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            "pagination": build_pagination_meta(
                current_page=self.page.number,
                page_size=self.get_page_size(self.request),
                total_items=self.page.paginator.count,
            ),
            "results": data,
        })