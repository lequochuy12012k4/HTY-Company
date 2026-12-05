from django.http import FileResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
<<<<<<< HEAD
from core.idempotency import idempotent_post
=======

>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from core.pagination import StandardResultsPagination, build_pagination_meta
from core.throttling import SearchRateThrottle, UploadRateThrottle
from core.utils import get_client_meta, get_page_params
from apps.documents.models import Favorite,Document
from apps.documents.permissions.document_permissions import CanModifyDocument
from apps.documents.serializers.document_serializer import DocumentSerializer
from apps.documents.services.document_service import DocumentService
from apps.documents.services.search_history_service import SearchHistoryService


def _parse_int(val):
    try:
        return int(val) if val is not None and val != "" else None
    except ValueError:
        return None


@extend_schema(tags=["Documents"])
class DocumentController(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated, CanModifyDocument]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_throttles(self):
        if self.action in ("create", "update", "partial_update"):
            return [UploadRateThrottle()]
        return super().get_throttles()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Document.objects.none()
        return DocumentService.get_queryset_for_user(self.request.user)

    def perform_create(self, serializer):
        DocumentService.create_document(
            serializer, self.request.user, meta=get_client_meta(self.request)
        )

<<<<<<< HEAD
    @idempotent_post(ttl=600)
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    def perform_update(self, serializer):
        raw_ver = self.request.data.get("version")
        try:
            expected_version = int(raw_ver) if raw_ver not in (None, "") else None
        except (TypeError, ValueError):
            expected_version = None

        DocumentService.update_document(
            serializer,
            self.request.user,
            expected_version=expected_version,
            meta=get_client_meta(self.request),
=======
    def perform_update(self, serializer):
        DocumentService.update_document(
            serializer, self.request.user, meta=get_client_meta(self.request)
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        )

    def perform_destroy(self, instance):
        DocumentService.delete_document(
            instance, self.request.user, meta=get_client_meta(self.request)
        )

    @extend_schema(request=None, responses={200: dict})
    @action(detail=True, methods=["post"])
    def favorite(self, request, pk=None):
        doc = self.get_object()
        is_fav = DocumentService.toggle_favorite(
            request.user, doc, meta=get_client_meta(request)
        )
        msg = "Đã thêm vào danh sách yêu thích" if is_fav else "Đã bỏ khỏi danh sách yêu thích"
        code = status.HTTP_201_CREATED if is_fav else status.HTTP_200_OK
        return Response({"is_favorited": is_fav, "message": msg}, status=code)

    @extend_schema(
        parameters=[OpenApiParameter("inline", OpenApiTypes.BOOL, required=False)],
        responses={(200, "application/octet-stream"): OpenApiTypes.BINARY},
    )
    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        doc = self.get_object()
        file_stream, file_name = DocumentService.get_download_info(
            doc, request.user, meta=get_client_meta(request)
        )
        inline = request.query_params.get("inline", "false").lower() == "true"

        response = FileResponse(
            file_stream,
            as_attachment=not inline,
            filename=file_name,
        )
        response["X-Content-Type-Options"] = "nosniff"
        return response


class FavoriteController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Documents"],
        parameters=[
            OpenApiParameter("page", OpenApiTypes.INT, required=False),
            OpenApiParameter("page_size", OpenApiTypes.INT, required=False),
        ],
        responses={200: DocumentSerializer(many=True)},
    )
    def get(self, request):
        fav_ids = Favorite.objects.filter(user=request.user).values_list("document_id", flat=True)
        docs = DocumentService.get_queryset_for_user(request.user).filter(id__in=fav_ids)

        paginator = StandardResultsPagination()
        page_qs = paginator.paginate_queryset(docs, request, view=self)
        serializer = DocumentSerializer(page_qs, many=True, context={"request": request})
        return paginator.get_paginated_response(serializer.data)


class DocumentSearchController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [SearchRateThrottle]

    @extend_schema(
        tags=["Search"],
        parameters=[
            OpenApiParameter("q", OpenApiTypes.STR, required=False, description="Từ khóa tìm kiếm"),
            OpenApiParameter("mode", OpenApiTypes.STR, enum=["smart", "phrase", "wildcard"], required=False),
            OpenApiParameter("file_type", OpenApiTypes.STR, required=False, description="VD: pdf,docx"),
            OpenApiParameter("author_id", OpenApiTypes.UUID, required=False),
            OpenApiParameter("department", OpenApiTypes.STR, required=False),
            OpenApiParameter("category_id", OpenApiTypes.UUID, required=False),
            OpenApiParameter("tag_ids", OpenApiTypes.STR, required=False, description="Danh sách UUID cách nhau bởi dấu phẩy"),
            OpenApiParameter("created_from", OpenApiTypes.DATE, required=False),
            OpenApiParameter("created_to", OpenApiTypes.DATE, required=False),
            OpenApiParameter("updated_from", OpenApiTypes.DATE, required=False),
            OpenApiParameter("updated_to", OpenApiTypes.DATE, required=False),
            OpenApiParameter("min_size", OpenApiTypes.INT, required=False),
            OpenApiParameter("max_size", OpenApiTypes.INT, required=False),
            OpenApiParameter("sort_by", OpenApiTypes.STR, enum=["relevance", "newest", "oldest", "largest", "smallest"], required=False),
            OpenApiParameter("page", OpenApiTypes.INT, required=False),
            OpenApiParameter("page_size", OpenApiTypes.INT, required=False),
        ],
        responses={200: DocumentSerializer(many=True)},
    )
    def get(self, request):
        params = request.query_params
        q = params.get("q", "").strip()
        page, page_size = get_page_params(request)

        if q:
            SearchHistoryService.record_search(request.user.id, q)

        file_type_raw = params.get("file_type", "")
        file_types = [x.strip() for x in file_type_raw.split(",") if x.strip()] or None

        tag_raw = params.get("tag_ids", "")
        tag_ids = [x.strip() for x in tag_raw.split(",") if x.strip()] or None

        docs, highlight_map, total = DocumentService.search_documents(
            user=request.user,
            query=q,
            search_mode=params.get("mode", "smart"),
            file_types=file_types,
            author_id=params.get("author_id"),
            department=params.get("department"),
            category_id=params.get("category_id"),
            tag_ids=tag_ids,
            created_from=params.get("created_from"),
            created_to=params.get("created_to"),
            updated_from=params.get("updated_from"),
            updated_to=params.get("updated_to"),
            min_size=_parse_int(params.get("min_size")),
            max_size=_parse_int(params.get("max_size")),
            sort_by=params.get("sort_by", "relevance"),
            page=page,
            page_size=page_size,
        )
        serialized = DocumentSerializer(docs, many=True, context={"request": request}).data
        for item in serialized:
            item["highlight"] = highlight_map.get(str(item["id"]), {})

        return Response({
            "pagination": build_pagination_meta(page, page_size, total),
            "results": serialized,
        })