from rest_framework import permissions
from apps.users.models import User


class CanManageAuthor(permissions.BasePermission):
    """Mọi user xem được; chỉ Admin hoặc Trưởng phòng được thêm/sửa/xóa tác giả"""
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role in (User.Role.ADMIN, User.Role.MANAGER)


class CanModifyDocument(permissions.BasePermission):
    """
    - Xem, Upload, Yêu thích: mọi user đã đăng nhập.
    - Sửa / Xóa tài liệu: Admin, Trưởng phòng cùng phòng với người upload, hoặc chính người upload.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS or view.action == "favorite":
            return True
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if user.role == User.Role.MANAGER and user.department and obj.uploaded_by.department == user.department:
            return True
        return obj.uploaded_by_id == user.id