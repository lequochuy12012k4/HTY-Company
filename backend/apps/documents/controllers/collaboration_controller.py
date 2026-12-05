from django.http import FileResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import permissions, serializers as drf_serializers, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

<<<<<<< HEAD
from core.idempotency import idempotent_post
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from core.pagination import StandardResultsPagination
from core.throttling import PublicShareRateThrottle
from core.utils import get_client_meta
from apps.documents.models import DocumentComment, DocumentShare, PublicShareLink
from apps.documents.permissions.document_permissions import is_document_owner_or_manager
from apps.documents.serializers.collaboration_serializer import (
    DocumentCommentSerializer,
    DocumentShareSerializer,
    PublicShareCreateSerializer,
    PublicShareLinkSerializer,
)
from apps.documents.services.collaboration_service import (
    DocumentCommentService,
    DocumentShareService,
    PublicShareService,
)
from apps.documents.services.document_service import DocumentService


def _get_accessible_doc_or_404(user, doc_id):
    return get_object_or_404(DocumentService.get_queryset_for_user(user), id=doc_id)


class DocumentShareListCreateController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Collaboration"], responses={200: DocumentShareSerializer(many=True)})
    def get(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xem danh sách chia sẻ tài liệu này.")
        shares = doc.shares.select_related("shared_with_user", "granted_by").all()
        return Response(DocumentShareSerializer(shares, many=True).data)

    @extend_schema(tags=["Collaboration"], request=DocumentShareSerializer, responses={201: DocumentShareSerializer})
    def post(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Chỉ chủ sở hữu, Trưởng phòng hoặc Admin mới được chia sẻ tài liệu.")
        serializer = DocumentShareSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        share = DocumentShareService.create_share(doc, serializer, request.user, meta=get_client_meta(request))
        return Response(DocumentShareSerializer(share).data, status=status.HTTP_201_CREATED)


class DocumentShareDetailController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Collaboration"], request=DocumentShareSerializer, responses={200: DocumentShareSerializer})
    def patch(self, request, doc_id, share_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền sửa quyền chia sẻ.")
        share = get_object_or_404(DocumentShare, id=share_id, document=doc)
        serializer = DocumentShareSerializer(share, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        DocumentShareService.update_share(serializer, request.user, meta=get_client_meta(request))
        return Response(DocumentShareSerializer(share).data)

<<<<<<< HEAD
    @extend_schema(tags=["Collaboration"], responses={200: OpenApiTypes.OBJECT})
=======
    @extend_schema(tags=["Collaboration"], responses={200: dict})
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def delete(self, request, doc_id, share_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền thu hồi chia sẻ.")
        share = get_object_or_404(DocumentShare, id=share_id, document=doc)
        DocumentShareService.delete_share(share, request.user, meta=get_client_meta(request))
        return Response({"message": "Đã thu hồi quyền chia sẻ."})


class DocumentCommentListCreateController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Collaboration"],
        parameters=[
            OpenApiParameter("page", OpenApiTypes.INT, required=False),
            OpenApiParameter("page_size", OpenApiTypes.INT, required=False),
        ],
        responses={200: DocumentCommentSerializer(many=True)},
    )
    def get(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        comments = doc.comments.filter(parent__isnull=True).select_related("user")
        paginator = StandardResultsPagination()
        page_qs = paginator.paginate_queryset(comments, request, view=self)
        return paginator.get_paginated_response(DocumentCommentSerializer(page_qs, many=True).data)

    @extend_schema(tags=["Collaboration"], request=DocumentCommentSerializer, responses={201: DocumentCommentSerializer})
<<<<<<< HEAD
    @idempotent_post(ttl=300)
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def post(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        serializer = DocumentCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = DocumentCommentService.create_comment(doc, serializer, request.user, meta=get_client_meta(request))
        return Response(DocumentCommentSerializer(comment).data, status=status.HTTP_201_CREATED)


class DocumentCommentDetailController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Collaboration"], request=DocumentCommentSerializer, responses={200: DocumentCommentSerializer})
    def patch(self, request, doc_id, comment_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        comment = get_object_or_404(DocumentComment, id=comment_id, document=doc)
        if comment.user_id != request.user.id:
            raise PermissionDenied("Chỉ người viết bình luận mới được sửa.")
        serializer = DocumentCommentSerializer(comment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

<<<<<<< HEAD
    @extend_schema(tags=["Collaboration"], responses={200: OpenApiTypes.OBJECT})
=======
    @extend_schema(tags=["Collaboration"], responses={200: dict})
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def delete(self, request, doc_id, comment_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        comment = get_object_or_404(DocumentComment, id=comment_id, document=doc)
        if comment.user_id != request.user.id and not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xóa bình luận này.")
        comment.delete()
        return Response({"message": "Đã xóa bình luận."})


class PublicShareManageController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Public Share"], responses={200: PublicShareLinkSerializer(many=True)})
    def get(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xem link chia sẻ công khai.")
        links = doc.public_links.select_related("created_by").all()
        return Response(PublicShareLinkSerializer(links, many=True, context={"request": request}).data)

    @extend_schema(tags=["Public Share"], request=PublicShareCreateSerializer, responses={201: PublicShareLinkSerializer})
<<<<<<< HEAD
    @idempotent_post(ttl=300)
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def post(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Chỉ chủ sở hữu, Trưởng phòng hoặc Admin mới được tạo link công khai.")
        serializer = PublicShareCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        link = PublicShareService.create_link(
            doc, serializer.validated_data, request.user, meta=get_client_meta(request)
        )
        return Response(
            PublicShareLinkSerializer(link, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class PublicShareRevokeController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Public Share"],
        request=inline_serializer(
            name="PublicShareToggleRequest",
            fields={"is_active": drf_serializers.BooleanField(required=False)},
        ),
        responses={200: PublicShareLinkSerializer},
    )
    def patch(self, request, doc_id, link_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        link = get_object_or_404(PublicShareLink, id=link_id, document=doc)
        if link.created_by_id != request.user.id and not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền khóa/mở khóa link này.")

        is_active = request.data.get("is_active")
        next_status = (not link.is_active) if is_active is None else bool(is_active)
        updated = PublicShareService.toggle_link_status(
            link, next_status, request.user, meta=get_client_meta(request)
        )
        return Response(PublicShareLinkSerializer(updated, context={"request": request}).data)

<<<<<<< HEAD
    @extend_schema(tags=["Public Share"], responses={200: OpenApiTypes.OBJECT})
=======
    @extend_schema(tags=["Public Share"], responses={200: dict})
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def delete(self, request, doc_id, link_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        link = get_object_or_404(PublicShareLink, id=link_id, document=doc)
        if link.created_by_id != request.user.id and not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xóa link này.")

        PublicShareService.delete_link(link, request.user, meta=get_client_meta(request))
        return Response({"message": "Đã xóa link chia sẻ công khai."})


class PublicShareAccessController(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [PublicShareRateThrottle]

<<<<<<< HEAD
    @extend_schema(tags=["Public Share"], responses={200: OpenApiTypes.OBJECT})
=======
    @extend_schema(tags=["Public Share"], responses={200: dict})
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def get(self, request, token):
        return Response(PublicShareService.get_public_metadata(token))

    @extend_schema(
        tags=["Public Share"],
        request=inline_serializer(
            name="PublicShareDownloadRequest",
            fields={"password": drf_serializers.CharField(required=False, allow_blank=True)},
        ),
        responses={(200, "application/octet-stream"): OpenApiTypes.BINARY},
    )
    def post(self, request, token):
        password = request.data.get("password", "")
        file_stream, file_name = PublicShareService.download_by_public_token(
            token, raw_password=password, meta=get_client_meta(request)
        )
        response = FileResponse(file_stream, as_attachment=True, filename=file_name)
        response["X-Content-Type-Options"] = "nosniff"
        return response