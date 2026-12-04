from django.db.models import Q
from rest_framework import permissions
from apps.users.models import User
from apps.documents.models import Document, DocumentShare


def is_document_owner_or_manager(user, doc: Document) -> bool:
    if user.role == User.Role.ADMIN or doc.uploaded_by_id == user.id:
        return True
    if (
        user.role == User.Role.MANAGER
        and user.department
        and doc.uploaded_by.department == user.department
        and doc.visibility != Document.Visibility.PRIVATE
    ):
        return True
    return False


def has_editor_access(user, doc: Document) -> bool:
    if is_document_owner_or_manager(user, doc):
        return True
    q = Q(shared_with_user=user)
    if user.department:
        q |= Q(shared_with_department=user.department)
    return DocumentShare.objects.filter(
        document=doc,
        permission=DocumentShare.Permission.EDITOR,
    ).filter(q).exists()


class CanManageAuthor(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role in (User.Role.ADMIN, User.Role.MANAGER)


class CanModifyDocument(permissions.BasePermission):
    """
    - Xem, Download, Yêu thích: mọi user nhìn thấy tài liệu (đã lọc ở get_queryset).
    - Sửa (PUT/PATCH): Owner, Admin, Manager cùng phòng (nếu không PRIVATE), hoặc Editor được share.
    - Xóa (DELETE): Chỉ Owner, Admin, hoặc Manager cùng phòng (nếu không PRIVATE).
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS or view.action == "favorite":
            return True
        if request.method in ("PUT", "PATCH"):
            return has_editor_access(request.user, obj)
        if request.method == "DELETE":
            return is_document_owner_or_manager(request.user, obj)
        return False


class CanManageDocumentShares(permissions.BasePermission):
    """Chỉ Owner, Admin hoặc Manager (tài liệu phòng) được quản lý chia sẻ & link công khai"""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        doc = obj if isinstance(obj, Document) else obj.document
        return is_document_owner_or_manager(request.user, doc)