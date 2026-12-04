from apps.audit.models import AuditLog


class AuditService:
    @staticmethod
    def log(
        action: str,
        resource_type: str,
        resource_id="",
        actor=None,
        actor_username: str = "",
        details: dict = None,
        meta: dict = None,
    ):
        meta = meta or {}
        username = actor.username if actor else actor_username
        return AuditLog.objects.create(
            actor=actor if (actor and getattr(actor, "is_authenticated", False)) else None,
            actor_username=username or "anonymous",
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id) if resource_id else "",
            details=details or {},
            ip_address=meta.get("ip_address"),
            user_agent=meta.get("user_agent", ""),
        )