from rest_framework import permissions
from apps.users.models import User


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsAdminOrManager(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (User.Role.ADMIN, User.Role.MANAGER)
        )


class CanAccessOrModifyUser(permissions.BasePermission):
    """
    - Admin: thao tác mọi user.
    - Trưởng phòng: chỉ xem được user cùng Phòng hoặc sửa chính mình.
    - Nhân viên: chỉ xem và sửa thông tin của chính mình.
    """
    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if request.method in permissions.SAFE_METHODS and user.role == User.Role.MANAGER:
            return obj.department == user.department and obj.department != ""
        return obj.id == user.id