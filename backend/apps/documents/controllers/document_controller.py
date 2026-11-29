from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView
from django.http import FileResponse
from core.pagination import StandardResultsPagination, build_pagination_meta
from core.throttling import UploadRateThrottle, SearchRateThrottle
from core.utils import get_client_meta, get_page_params
from apps.documents.models import Favorite
from apps.documents.permissions.document_permissions import CanModifyDocument
from apps.documents.serializers.document_serializer import DocumentSerializer
from apps.documents.services.document_service import DocumentService


class DocumentController(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated, CanModifyDocument]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_throttles(self):
        if self.action in ("create", "update", "partial_update"):
            return [UploadRateThrottle()]
        return super().get_throttles()

    def get_queryset(self):
        return DocumentService.get_queryset_for_user(self.request.user)

    def perform_create(self, serializer):
        DocumentService.create_document(
            serializer, self.request.user, meta=get_client_meta(self.request)
        )

    def perform_update(self, serializer):
        DocumentService.update_document(
            serializer, self.request.user, meta=get_client_meta(self.request)
        )

    def perform_destroy(self, instance):
        DocumentService.delete_document(
            instance, self.request.user, meta=get_client_meta(self.request)
        )

    @action(detail=True, methods=["post"])
    def favorite(self, request, pk=None):
        doc = self.get_object()
        is_fav = DocumentService.toggle_favorite(
            request.user, doc, meta=get_client_meta(request)
        )
        msg = "Đã thêm vào danh sách yêu thích" if is_fav else "Đã bỏ khỏi danh sách yêu thích"
        code = status.HTTP_201_CREATED if is_fav else status.HTTP_200_OK
        return Response({"is_favorited": is_fav, "message": msg}, status=code)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        """Tải hoặc xem trước file tài liệu có xác thực Token"""
        doc = self.get_object()
        file_path, file_name = DocumentService.get_download_info(
            doc, request.user, meta=get_client_meta(request)
        )
        inline = request.query_params.get("inline", "false").lower() == "true"

        response = FileResponse(
            open(file_path, "rb"),
            as_attachment=not inline,
            filename=file_name,
        )
        response["X-Content-Type-Options"] = "nosniff"
        return response

class FavoriteController(APIView):
    permission_classes = [permissions.IsAuthenticated]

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

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        file_type = request.query_params.get("file_type")
        author_id = request.query_params.get("author_id")
        page, page_size = get_page_params(request)

        docs, highlight_map, total = DocumentService.search_documents(
            request.user, q, file_type, author_id, page=page, page_size=page_size
        )
        serialized = DocumentSerializer(docs, many=True, context={"request": request}).data
        for item in serialized:
            item["highlight"] = highlight_map.get(str(item["id"]), {})

        return Response({
            "pagination": build_pagination_meta(page, page_size, total),
            "results": serialized,
        })