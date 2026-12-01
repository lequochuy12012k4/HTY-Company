from django.db import transaction
from django.db.models import Q
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.users.models import User
from .redis_token_service import RedisTokenService

DEPARTMENT_DIVISIONS_MAP = {
    # "IT": [
    #     "Phần mềm",
    #     "Ban Hạ tầng & Bảo mật",
    #     "Ban Dữ liệu & AI",
    # ],
    # "Phòng Kỹ thuật": [
    #     "Ban Phát triển sản phẩm",
    #     "Ban Bảo trì & Vận hành",
    #     "Ban Kiểm thử (QA/QC)",
    # ],
    # "Phòng Kinh doanh": [
    #     "Ban Phát triển thị trường",
    #     "Ban Chăm sóc khách hàng",
    #     "Ban Marketing",
    # ],
    # "Phòng Nhân sự": [
    #     "Ban Tuyển dụng & Đào tạo",
    #     "Ban Tiền lương & Phúc lợi (C&B)",
    # ],
    # "Phòng Kế toán - Tài chính": [
    #     "Ban Kế toán tổng hợp",
    #     "Ban Kiểm soát tài chính",
    # ],
}

DEPARTMENT_OPTIONS = list(DEPARTMENT_DIVISIONS_MAP.keys())
DIVISION_OPTIONS = [div for divs in DEPARTMENT_DIVISIONS_MAP.values() for div in divs]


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
                | Q(fullName__icontains=search)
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