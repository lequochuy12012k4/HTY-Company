from django.db import transaction
from django.db.models import Q
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.users.models import User
from .redis_token_service import RedisTokenService

DEPARTMENT_OPTIONS = [
    "IT",
    "Phòng Kỹ thuật",
    "Phòng Kinh doanh",
    "Phòng Nhân sự",
    "Phòng Kế toán - Tài chính",
]

DIVISION_OPTIONS = [
    "Phần mềm",
    "Ban Hạ tầng & Bảo mật",
    "Ban Chăm sóc khách hàng",
    "Ban Tuyển dụng & Đào tạo",
]


class UserService:
    @staticmethod
    def get_filtered_users(current_user: User, params: dict):
        qs = User.objects.all()

        if current_user.role == User.Role.MANAGER:
            if current_user.department:
                qs = qs.filter(department=current_user.department)
            else:
                qs = qs.filter(id=current_user.id)
        elif current_user.role == User.Role.STAFF:
            qs = qs.filter(id=current_user.id)

        search = params.get("search", "").strip()
        if search:
            qs = qs.filter(
                Q(username__icontains=search)
                | Q(full_name__icontains=search)
                | Q(email__icontains=search)
            )
        if params.get("role"):
            qs = qs.filter(role=params["role"])
        if params.get("department"):
            qs = qs.filter(department=params["department"])
        if params.get("division"):
            qs = qs.filter(division=params["division"])

        return qs

    @staticmethod
    @transaction.atomic
    def create_user(serializer, actor: User, meta=None):
        user = serializer.save()
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="User",
            resource_id=user.id,
            actor=actor,
            details={"username": user.username, "role": user.role, "department": user.department},
            meta=meta,
        )
        return user

    @staticmethod
    @transaction.atomic
    def update_user(serializer, actor: User, meta=None):
        old_role = serializer.instance.role
        old_active = serializer.instance.is_active
        user = serializer.save()

        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="User",
            resource_id=user.id,
            actor=actor,
            details={
                "username": user.username,
                "role_changed": f"{old_role} -> {user.role}" if old_role != user.role else None,
                "active_changed": f"{old_active} -> {user.is_active}" if old_active != user.is_active else None,
            },
            meta=meta,
        )

        if not user.is_active or user.role != old_role:
            transaction.on_commit(lambda: RedisTokenService.revoke_all_user_sessions(user.id))
        return user

    @staticmethod
    @transaction.atomic
    def delete_user(instance: User, actor: User, meta=None):
        target_id = str(instance.id)
        target_username = instance.username
        instance.delete()

        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="User",
            resource_id=target_id,
            actor=actor,
            details={"deleted_username": target_username},
            meta=meta,
        )
        transaction.on_commit(lambda: RedisTokenService.revoke_all_user_sessions(target_id))