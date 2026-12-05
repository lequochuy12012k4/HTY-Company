from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
<<<<<<< HEAD
from django.db.models import Count
=======

>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from core.pagination import build_pagination_meta
from core.throttling import SearchRateThrottle
from core.utils import get_client_meta, get_page_params
from apps.documents.models import Author
from apps.documents.permissions.document_permissions import CanManageAuthor
from apps.documents.serializers.author_serializer import AuthorSerializer
from apps.documents.serializers.document_serializer import DocumentSerializer
from apps.documents.services.author_service import AuthorService
from apps.documents.services.document_service import DocumentService


@extend_schema(tags=["Authors"])
class AuthorController(viewsets.ModelViewSet):
<<<<<<< HEAD
    queryset = Author.objects.annotate(doc_count=Count("documents")).all()
=======
    queryset = Author.objects.all()
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    serializer_class = AuthorSerializer
    permission_classes = [CanManageAuthor]

    def perform_create(self, serializer):
        AuthorService.create_author(
            serializer, self.request.user, meta=get_client_meta(self.request)
        )

    def perform_update(self, serializer):
        AuthorService.update_author(
            serializer, self.request.user, meta=get_client_meta(self.request)
        )

    def perform_destroy(self, instance):
        AuthorService.delete_author(
            instance, self.request.user, meta=get_client_meta(self.request)
        )


class AuthorSearchController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [SearchRateThrottle]

    @extend_schema(
        tags=["Search"],
        parameters=[
            OpenApiParameter("q", OpenApiTypes.STR, required=False),
            OpenApiParameter("department", OpenApiTypes.STR, required=False),
            OpenApiParameter("page", OpenApiTypes.INT, required=False),
            OpenApiParameter("page_size", OpenApiTypes.INT, required=False),
        ],
        responses={200: AuthorSerializer(many=True)},
    )
    def get(self, request):
        q = request.query_params.get("q", "").strip()
        department = request.query_params.get("department")
        page, page_size = get_page_params(request)

        authors, highlight_map, total = AuthorService.search_authors(
            q, department, page=page, page_size=page_size
        )
        serialized = AuthorSerializer(authors, many=True).data
        for item in serialized:
            item["highlight"] = highlight_map.get(str(item["id"]), {})

        return Response({
            "pagination": build_pagination_meta(page, page_size, total),
            "results": serialized,
        })


class GlobalSearchController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [SearchRateThrottle]

    @extend_schema(
        tags=["Search"],
        parameters=[
            OpenApiParameter("q", OpenApiTypes.STR, required=False),
            OpenApiParameter("page", OpenApiTypes.INT, required=False),
            OpenApiParameter("page_size", OpenApiTypes.INT, required=False),
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        q = request.query_params.get("q", "").strip()
        page, page_size = get_page_params(request)

        docs, doc_highlights, doc_total = DocumentService.search_documents(
            request.user, q, page=page, page_size=page_size
        )
        docs_data = DocumentSerializer(docs, many=True, context={"request": request}).data
        for item in docs_data:
            item["highlight"] = doc_highlights.get(str(item["id"]), {})

        authors, author_highlights, author_total = AuthorService.search_authors(
            q, page=page, page_size=page_size
        )
        authors_data = AuthorSerializer(authors, many=True).data
        for item in authors_data:
            item["highlight"] = author_highlights.get(str(item["id"]), {})

        return Response({
            "documents": {
                "pagination": build_pagination_meta(page, page_size, doc_total),
                "results": docs_data,
            },
            "authors": {
                "pagination": build_pagination_meta(page, page_size, author_total),
                "results": authors_data,
            },
        })