from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import status, permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from core.pagination import StandardResultsPagination
from core.throttling import PublicShareRateThrottle
from core.utils import get_client_meta
from apps.documents.models import DocumentShare, DocumentComment, PublicShareLink
from apps.documents.permissions.document_permissions import is_document_owner_or_manager
from apps.documents.serializers.collaboration_serializer import (
    DocumentShareSerializer,
    DocumentCommentSerializer,
    PublicShareLinkSerializer,
    PublicShareCreateSerializer,
)
from apps.documents.services.document_service import DocumentService
from apps.documents.services.collaboration_service import (
    DocumentShareService,
    DocumentCommentService,
    PublicShareService,
)


def _get_accessible_doc_or_404(user, doc_id):
    return get_object_or_404(DocumentService.get_queryset_for_user(user), id=doc_id)


class DocumentShareListCreateController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xem danh sách chia sẻ tài liệu này.")
        shares = doc.shares.select_related("shared_with_user", "granted_by").all()
        return Response(DocumentShareSerializer(shares, many=True).data)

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

    def patch(self, request, doc_id, share_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền sửa quyền chia sẻ.")
        share = get_object_or_404(DocumentShare, id=share_id, document=doc)
        serializer = DocumentShareSerializer(share, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        DocumentShareService.update_share(serializer, request.user, meta=get_client_meta(request))
        return Response(DocumentShareSerializer(share).data)

    def delete(self, request, doc_id, share_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền thu hồi chia sẻ.")
        share = get_object_or_404(DocumentShare, id=share_id, document=doc)
        DocumentShareService.delete_share(share, request.user, meta=get_client_meta(request))
        return Response({"message": "Đã thu hồi quyền chia sẻ."})


class DocumentCommentListCreateController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        comments = doc.comments.filter(parent__isnull=True).select_related("user")
        paginator = StandardResultsPagination()
        page_qs = paginator.paginate_queryset(comments, request, view=self)
        return paginator.get_paginated_response(DocumentCommentSerializer(page_qs, many=True).data)

    def post(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        serializer = DocumentCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = DocumentCommentService.create_comment(doc, serializer, request.user, meta=get_client_meta(request))
        return Response(DocumentCommentSerializer(comment).data, status=status.HTTP_201_CREATED)


class DocumentCommentDetailController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, doc_id, comment_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        comment = get_object_or_404(DocumentComment, id=comment_id, document=doc)
        if comment.user_id != request.user.id:
            raise PermissionDenied("Chỉ người viết bình luận mới được sửa.")
        serializer = DocumentCommentSerializer(comment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, doc_id, comment_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        comment = get_object_or_404(DocumentComment, id=comment_id, document=doc)
        if comment.user_id != request.user.id and not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xóa bình luận này.")
        comment.delete()
        return Response({"message": "Đã xóa bình luận."})


class PublicShareManageController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, doc_id):
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        if not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xem link chia sẻ công khai.")
        links = doc.public_links.select_related("created_by").all()
        return Response(PublicShareLinkSerializer(links, many=True, context={"request": request}).data)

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

    def patch(self, request, doc_id, link_id):
        """Khóa hoặc mở khóa link chia sẻ công khai"""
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

    def delete(self, request, doc_id, link_id):
        """Xóa hẳn link chia sẻ công khai (người tạo link hoặc Owner/Manager/Admin)"""
        doc = _get_accessible_doc_or_404(request.user, doc_id)
        link = get_object_or_404(PublicShareLink, id=link_id, document=doc)
        if link.created_by_id != request.user.id and not is_document_owner_or_manager(request.user, doc):
            raise PermissionDenied("Bạn không có quyền xóa link này.")

        PublicShareService.delete_link(link, request.user, meta=get_client_meta(request))
        return Response({"message": "Đã xóa link chia sẻ công khai."})

class PublicShareAccessController(APIView):
    """Endpoint công khai cho người ngoài xem thông tin & tải file bằng token"""
    permission_classes = [permissions.AllowAny]
    throttle_classes = [PublicShareRateThrottle]

    def get(self, request, token):
        return Response(PublicShareService.get_public_metadata(token))

    def post(self, request, token):
        password = request.data.get("password", "")
        file_path, file_name = PublicShareService.download_by_public_token(
            token, raw_password=password, meta=get_client_meta(request)
        )
        response = FileResponse(open(file_path, "rb"), as_attachment=True, filename=file_name)
        response["X-Content-Type-Options"] = "nosniff"
        return response