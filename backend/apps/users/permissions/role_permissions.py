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
    - Admin: toàn quyền.
    - Trưởng phòng: xem nhân sự cùng phòng; chỉ sửa được Nhân viên (STAFF) cùng phòng hoặc chính mình.
    - Nhân viên: chỉ xem và sửa chính mình.
    """
    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if obj.id == user.id:
            return True
        if user.role == User.Role.MANAGER and user.department and obj.department == user.department:
            if request.method in permissions.SAFE_METHODS:
                return True
            if request.method in ("PUT", "PATCH"):
                return obj.role == User.Role.STAFF
        return False

class CanManageDivision(permissions.BasePermission):
    """
    - Xem: mọi user đã đăng nhập.
    - Thêm / Sửa / Xóa Ban: Admin (mọi phòng) hoặc Trưởng phòng (chỉ thuộc phòng của mình).
    """
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role == User.Role.ADMIN or (
            request.user.role == User.Role.MANAGER and bool(request.user.department)
        )

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.role == User.Role.ADMIN:
            return True
        if request.user.role == User.Role.MANAGER:
            return obj.department.name == request.user.department
        return False