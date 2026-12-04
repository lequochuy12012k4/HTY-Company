from datetime import timedelta
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from core.throttling import redis_client
from apps.audit.models import AuditLog
from apps.documents.models import Document
from apps.users.models import User


class AnalyticsService:
    @staticmethod
    def _count_online_users_from_redis() -> int:
        user_ids = set()
        for key in redis_client.scan_iter(match="hty_company:auth:refresh:*"):
            # Format key: hty_company:auth:refresh:<user_id>:<jti>
            parts = key.split(":")
            if len(parts) >= 4:
                user_ids.add(parts[3])
        return len(user_ids)

    @staticmethod
    def get_dashboard_analytics(days: int = 30) -> dict:
        since = timezone.now() - timedelta(days=days)

        doc_agg = Document.objects.aggregate(
            total_documents=Count("id"),
            total_storage_bytes=Sum("file_size"),
        )

        summary = {
            "total_documents": doc_agg["total_documents"] or 0,
            "total_storage_bytes": doc_agg["total_storage_bytes"] or 0,
            "total_users": User.objects.count(),
            "active_users": User.objects.filter(is_active=True).count(),
            "online_users": AnalyticsService._count_online_users_from_redis(),
            "total_downloads": AuditLog.objects.filter(action=AuditLog.Action.DOWNLOAD).count(),
        }

        uploads_qs = (
            Document.objects.filter(created_at__gte=since)
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(count=Count("id"), total_size=Sum("file_size"))
            .order_by("date")
        )
        uploads_over_time = [
            {
                "date": item["date"].isoformat(),
                "count": item["count"],
                "total_size": item["total_size"] or 0,
            }
            for item in uploads_qs
        ]

        by_file_type = list(
            Document.objects.values("file_type")
            .annotate(count=Count("id"), total_size=Sum("file_size"))
            .order_by("-count")
        )

        top_users = list(
            Document.objects.values(
                "uploaded_by__id",
                "uploaded_by__username",
                "uploaded_by__fullName",
                "uploaded_by__department",
            )
            .annotate(upload_count=Count("id"), total_size=Sum("file_size"))
            .order_by("-upload_count")[:5]
        )

        top_departments = list(
            Document.objects.values("uploaded_by__department")
            .annotate(upload_count=Count("id"), total_size=Sum("file_size"))
            .order_by("-upload_count")[:5]
        )

        audit_summary = list(
            AuditLog.objects.filter(created_at__gte=since)
            .values("action")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        return {
            "summary": summary,
            "uploads_over_time": uploads_over_time,
            "by_file_type": by_file_type,
            "top_users": top_users,
            "top_departments": top_departments,
            "audit_summary": audit_summary,
        }