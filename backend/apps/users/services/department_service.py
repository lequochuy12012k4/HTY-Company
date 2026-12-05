from django.db import transaction
<<<<<<< HEAD
from core.cache import CacheService
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.users.models import Department, Division, User
from .user_service import DEPARTMENT_DIVISIONS_MAP


class DepartmentService:
    @staticmethod
    def ensure_default_departments():
        if Department.objects.exists():
            return
        with transaction.atomic():
            for dept_name, div_names in DEPARTMENT_DIVISIONS_MAP.items():
                dept = Department.objects.create(name=dept_name)
                for div_name in div_names:
                    Division.objects.create(department=dept, name=div_name)

    @staticmethod
    def get_department_divisions_map() -> dict[str, list[str]]:
        DepartmentService.ensure_default_departments()
        depts = Department.objects.prefetch_related("divisions").all()
        return {d.name: [div.name for div in d.divisions.all()] for d in depts}

    @staticmethod
    @transaction.atomic
    def create_department(serializer, actor, meta=None):
        dept = serializer.save()
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Department",
            resource_id=dept.id,
            actor=actor,
            details={"name": dept.name},
            meta=meta,
        )
<<<<<<< HEAD
        transaction.on_commit(lambda: CacheService.delete("users_options"))
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return dept

    @staticmethod
    @transaction.atomic
    def update_department(serializer, actor, meta=None):
        old_name = serializer.instance.name
        dept = serializer.save()
        if old_name != dept.name:
            User.objects.filter(department=old_name).update(department=dept.name)
<<<<<<< HEAD

=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Department",
            resource_id=dept.id,
            actor=actor,
            details={"old_name": old_name, "new_name": dept.name},
            meta=meta,
        )
<<<<<<< HEAD
        transaction.on_commit(lambda: CacheService.delete("users_options"))
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return dept

    @staticmethod
    @transaction.atomic
    def delete_department(instance: Department, actor, meta=None):
        dept_id = str(instance.id)
        dept_name = instance.name
        instance.delete()
<<<<<<< HEAD

=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="Department",
            resource_id=dept_id,
            actor=actor,
            details={"name": dept_name},
            meta=meta,
        )
<<<<<<< HEAD
        transaction.on_commit(lambda: CacheService.delete("users_options"))
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    @staticmethod
    @transaction.atomic
    def create_division(serializer, actor, meta=None):
        div = serializer.save()
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Division",
            resource_id=div.id,
            actor=actor,
            details={"department": div.department.name, "name": div.name},
            meta=meta,
        )
<<<<<<< HEAD
        transaction.on_commit(lambda: CacheService.delete("users_options"))
        return div

    @staticmethod
    @transaction.atomic
    def update_division(serializer, actor, meta=None):
        old_name = serializer.instance.name
        div = serializer.save()
        if old_name != div.name:
            User.objects.filter(
                department=div.department.name, division=old_name
            ).update(division=div.name)

        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Division",
            resource_id=div.id,
            actor=actor,
            details={
                "department": div.department.name,
                "old_name": old_name,
                "new_name": div.name,
            },
            meta=meta,
        )
        transaction.on_commit(lambda: CacheService.delete("users_options"))
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return div

    @staticmethod
    @transaction.atomic
    def delete_division(instance: Division, actor, meta=None):
        div_id = str(instance.id)
        details = {"department": instance.department.name, "name": instance.name}
        instance.delete()
<<<<<<< HEAD

=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="Division",
            resource_id=div_id,
            actor=actor,
            details=details,
            meta=meta,
<<<<<<< HEAD
        )
        transaction.on_commit(lambda: CacheService.delete("users_options"))
=======
        )
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
