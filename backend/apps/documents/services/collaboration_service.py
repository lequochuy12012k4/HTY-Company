import os
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, NotFound, PermissionDenied

from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Document, DocumentComment, DocumentShare, PublicShareLink
from .kafka_producer import publish_document_event


class DocumentShareService:
    @staticmethod
    @transaction.atomic
    def create_share(doc: Document, serializer, actor, meta=None):
        validated = serializer.validated_data
        target_user = validated.get("shared_with_user")
        target_dept = validated.get("shared_with_department", "")
        permission = validated.get("permission", DocumentShare.Permission.VIEWER)

        if target_user:
            share, _ = DocumentShare.objects.update_or_create(
                document=doc,
                shared_with_user=target_user,
                defaults={"permission": permission, "granted_by": actor, "shared_with_department": ""},
            )
        else:
            share, _ = DocumentShare.objects.update_or_create(
                document=doc,
                shared_with_department=target_dept,
                defaults={"permission": permission, "granted_by": actor, "shared_with_user": None},
            )

        AuditService.log(
            action=AuditLog.Action.SHARE,
            resource_type="DocumentShare",
            resource_id=share.id,
            actor=actor,
            details={
                "document_id": str(doc.id),
                "target_user": target_user.email if target_user else None,
                "target_department": target_dept or None,
                "permission": permission,
            },
            meta=meta,
        )

        def _after_commit():
            from apps.notifications.services.notification_producer import publish_notification_event

            publish_document_event("DOCUMENT_UPDATED", doc.id)
            publish_notification_event(
                "NOTIFY_DOCUMENT_SHARED",
                {
                    "document_id": str(doc.id),
                    "actor_id": str(actor.id),
                    "target_user_id": str(target_user.id) if target_user else None,
                    "target_department": target_dept or None,
                    "permission": permission,
                },
            )

        transaction.on_commit(_after_commit)
        return share

    @staticmethod
    @transaction.atomic
    def update_share(serializer, actor, meta=None):
        share = serializer.save()
        AuditService.log(
            action=AuditLog.Action.SHARE,
            resource_type="DocumentShare",
            resource_id=share.id,
            actor=actor,
            details={"document_id": str(share.document_id), "permission": share.permission},
            meta=meta,
        )
        return share

    @staticmethod
    @transaction.atomic
    def delete_share(share: DocumentShare, actor, meta=None):
        doc_id = str(share.document_id)
        share_id = str(share.id)
        share.delete()
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="DocumentShare",
            resource_id=share_id,
            actor=actor,
            details={"document_id": doc_id},
            meta=meta,
        )
        transaction.on_commit(lambda: publish_document_event("DOCUMENT_UPDATED", doc_id))


class DocumentCommentService:
    @staticmethod
    @transaction.atomic
    def create_comment(doc: Document, serializer, actor, meta=None):
        comment = serializer.save(document=doc, user=actor)
        AuditService.log(
            action=AuditLog.Action.COMMENT,
            resource_type="DocumentComment",
            resource_id=comment.id,
            actor=actor,
            details={
                "document_id": str(doc.id),
                "parent_id": str(comment.parent_id) if comment.parent_id else None,
            },
            meta=meta,
        )

        def _after_commit():
            from apps.notifications.services.notification_producer import publish_notification_event

            publish_notification_event(
                "NOTIFY_COMMENT_ADDED",
                {
                    "document_id": str(doc.id),
                    "actor_id": str(actor.id),
                    "parent_author_id": str(comment.parent.user_id) if comment.parent else None,
                    "preview": comment.content[:80],
                },
            )

        transaction.on_commit(_after_commit)
        return comment


class PublicShareService:
    @staticmethod
    @transaction.atomic
    def create_link(doc: Document, data: dict, actor, meta=None) -> PublicShareLink:
        raw_password = (data.get("password") or "").strip()
        link = PublicShareLink.objects.create(
            document=doc,
            expires_at=data["expires_at"],
            max_downloads=data.get("max_downloads"),
            password_hash=make_password(raw_password) if raw_password else "",
            created_by=actor,
        )
        AuditService.log(
            action=AuditLog.Action.SHARE,
            resource_type="PublicShareLink",
            resource_id=link.id,
            actor=actor,
            details={
                "document_id": str(doc.id),
                "has_password": bool(raw_password),
                "expires_at": link.expires_at.isoformat(),
            },
            meta=meta,
        )
        return link

    @staticmethod
    @transaction.atomic
    def toggle_link_status(link: PublicShareLink, is_active: bool, actor, meta=None) -> PublicShareLink:
        link.is_active = is_active
        link.save(update_fields=["is_active"])
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="PublicShareLink",
            resource_id=link.id,
            actor=actor,
            details={"document_id": str(link.document_id), "is_active": is_active},
            meta=meta,
        )
        return link

    @staticmethod
    @transaction.atomic
    def delete_link(link: PublicShareLink, actor, meta=None):
        link_id = str(link.id)
        doc_id = str(link.document_id)
        link.delete()
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="PublicShareLink",
            resource_id=link_id,
            actor=actor,
            details={"document_id": doc_id},
            meta=meta,
        )

    @staticmethod
    def _validate_link(link: PublicShareLink):
        if not link or not link.is_active:
            raise NotFound("Link chia sẻ không tồn tại hoặc đã bị thu hồi.")
        if link.expires_at <= timezone.now():
            raise PermissionDenied("Link chia sẻ đã hết hạn.")
        if link.max_downloads is not None and link.download_count >= link.max_downloads:
            raise PermissionDenied("Link chia sẻ đã đạt giới hạn lượt tải.")

    @staticmethod
    def get_public_metadata(token: str) -> dict:
        link = PublicShareLink.objects.select_related("document").filter(token=token).first()
        PublicShareService._validate_link(link)
        doc = link.document
        return {
            "document_title": doc.title,
            "description": doc.description,
            "file_name": os.path.basename(doc.file.name) if doc.file else "",
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "requires_password": bool(link.password_hash),
            "expires_at": link.expires_at,
            "remaining_downloads": (
                max(0, link.max_downloads - link.download_count)
                if link.max_downloads is not None
                else None
            ),
        }

    @staticmethod
    @transaction.atomic
    def download_by_public_token(token: str, raw_password: str = "", meta=None):
        link = (
            PublicShareLink.objects.select_for_update()
            .select_related("document")
            .filter(token=token)
            .first()
        )
        PublicShareService._validate_link(link)

        if link.password_hash:
            if not raw_password or not check_password(raw_password, link.password_hash):
                raise AuthenticationFailed("Mật khẩu truy cập tài liệu không đúng.")

        doc = link.document
        if not doc.file or not doc.file.storage.exists(doc.file.name):
            raise NotFound("File tài liệu không tồn tại.")

        link.download_count += 1
        link.save(update_fields=["download_count"])

        AuditService.log(
            action=AuditLog.Action.DOWNLOAD,
            resource_type="PublicShareLink",
            resource_id=link.id,
            actor_username="public_guest",
            details={"document_id": str(doc.id), "download_count": link.download_count},
            meta=meta,
        )
        return doc.file.open("rb"), os.path.basename(doc.file.name)