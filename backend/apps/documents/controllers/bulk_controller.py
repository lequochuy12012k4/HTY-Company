from django.http import FileResponse, HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.utils import get_client_meta
from apps.documents.serializers.bulk_serializer import (
    BulkIdsSerializer,
    BulkMoveSerializer,
    BulkShareSerializer,
    BulkTagSerializer,
)
from apps.documents.services.bulk_service import BulkDocumentService


class BulkDeleteController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Bulk & Export"], request=BulkIdsSerializer, responses={200: dict})
    def post(self, request):
        serializer = BulkIdsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        count = BulkDocumentService.bulk_delete(
            request.user, serializer.validated_data["document_ids"], meta=get_client_meta(request)
        )
        return Response({"message": f"Đã xóa {count} tài liệu.", "count": count})


class BulkMoveController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Bulk & Export"], request=BulkMoveSerializer, responses={200: dict})
    def post(self, request):
        serializer = BulkMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        count = BulkDocumentService.bulk_move(
            request.user,
            serializer.validated_data["document_ids"],
            serializer.validated_data["category_id"],
            meta=get_client_meta(request),
        )
        return Response({"message": f"Đã di chuyển {count} tài liệu.", "count": count})


class BulkTagController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Bulk & Export"], request=BulkTagSerializer, responses={200: dict})
    def post(self, request):
        serializer = BulkTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        count = BulkDocumentService.bulk_tag(
            request.user,
            serializer.validated_data["document_ids"],
            serializer.validated_data["tag_ids"],
            mode=serializer.validated_data["mode"],
            meta=get_client_meta(request),
        )
        return Response({"message": f"Đã cập nhật thẻ cho {count} tài liệu.", "count": count})


class BulkShareController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Bulk & Export"], request=BulkShareSerializer, responses={201: dict})
    def post(self, request):
        serializer = BulkShareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        count = BulkDocumentService.bulk_share(
            request.user,
            data["document_ids"],
            data.get("shared_with_user"),
            data.get("shared_with_department", ""),
            data["permission"],
            meta=get_client_meta(request),
        )
        return Response({"message": f"Đã chia sẻ {count} tài liệu.", "count": count}, status=status.HTTP_201_CREATED)


class BulkDownloadZipController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Bulk & Export"],
        request=BulkIdsSerializer,
        responses={(200, "application/zip"): OpenApiTypes.BINARY},
    )
    def post(self, request):
        serializer = BulkIdsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tmp_zip = BulkDocumentService.build_bulk_zip(
            request.user, serializer.validated_data["document_ids"], meta=get_client_meta(request)
        )
        return FileResponse(tmp_zip, as_attachment=True, filename="hty_documents.zip")


class DocumentExportController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Bulk & Export"],
        parameters=[
            OpenApiParameter("format", OpenApiTypes.STR, enum=["xlsx", "csv"], required=False),
            OpenApiParameter("ids", OpenApiTypes.STR, required=False, description="Danh sách UUID cách nhau bởi dấu phẩy"),
        ],
        responses={(200, "application/octet-stream"): OpenApiTypes.BINARY},
    )
    def get(self, request):
        export_format = request.query_params.get("format", "xlsx").lower()
        ids_raw = request.query_params.get("ids", "")
        doc_ids = [x.strip() for x in ids_raw.split(",") if x.strip()] or None

        content, content_type, filename = BulkDocumentService.export_metadata(
            request.user, doc_ids=doc_ids, export_format=export_format
        )
        response = HttpResponse(content, content_type=content_type)
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response