import csv
import io
import os
import shutil
import tempfile
import zipfile
import openpyxl
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Category, DocumentShare, Tag
from apps.documents.permissions.document_permissions import (
    has_editor_access,
    is_document_owner_or_manager,
)
from .document_service import DocumentService
from .kafka_producer import publish_document_event

User = get_user_model()
MAX_ZIP_BYTES = 100 * 1024 * 1024


class BulkDocumentService:
    @staticmethod
    def _get_accessible_docs(user, doc_ids: list):
        docs = list(DocumentService.get_queryset_for_user(user).filter(id__in=doc_ids))
        if len(docs) != len(set(str(d) for d in doc_ids)):
            raise NotFound("Một số tài liệu không tồn tại hoặc bạn không có quyền truy cập.")
        return docs

    @staticmethod
    @transaction.atomic
    def bulk_delete(user, doc_ids: list, meta=None) -> int:
        docs = BulkDocumentService._get_accessible_docs(user, doc_ids)
        for doc in docs:
            if not is_document_owner_or_manager(user, doc):
                raise PermissionDenied(f"Bạn không có quyền xóa tài liệu '{doc.title}'.")

        deleted_ids = [str(d.id) for d in docs]
        file_fields = [d.file for d in docs if d.file]

        for doc in docs:
            doc.delete()

        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="DocumentBulk",
            actor=user,
            details={"count": len(deleted_ids), "document_ids": deleted_ids},
            meta=meta,
        )

        def _after_commit():
            for did in deleted_ids:
                publish_document_event("DOCUMENT_DELETED", did)
            for f in file_fields:
                f.delete(save=False)

        transaction.on_commit(_after_commit)
        return len(deleted_ids)

    @staticmethod
    @transaction.atomic
    def bulk_move(user, doc_ids: list, category_id, meta=None) -> int:
        docs = BulkDocumentService._get_accessible_docs(user, doc_ids)
        for doc in docs:
            if not has_editor_access(user, doc):
                raise PermissionDenied(f"Bạn không có quyền chỉnh sửa tài liệu '{doc.title}'.")

        category = None
        if category_id:
            category = Category.objects.filter(id=category_id).first()
            if not category:
                raise NotFound("Danh mục không tồn tại.")

        target_ids = [d.id for d in docs]
        DocumentService.get_queryset_for_user(user).filter(id__in=target_ids).update(
            category=category, updated_at=timezone.now()
        )

        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="DocumentBulk",
            actor=user,
            details={
                "action": "bulk_move",
                "category": category.name if category else None,
                "count": len(target_ids),
            },
            meta=meta,
        )

        transaction.on_commit(
            lambda: [publish_document_event("DOCUMENT_UPDATED", did) for did in target_ids]
        )
        return len(target_ids)

    @staticmethod
    @transaction.atomic
    def bulk_tag(user, doc_ids: list, tag_ids: list, mode: str = "add", meta=None) -> int:
        docs = BulkDocumentService._get_accessible_docs(user, doc_ids)
        for doc in docs:
            if not has_editor_access(user, doc):
                raise PermissionDenied(f"Bạn không có quyền gắn thẻ tài liệu '{doc.title}'.")

        tags = list(Tag.objects.filter(id__in=tag_ids))
        for doc in docs:
            if mode == "replace":
                doc.tags.set(tags)
            else:
                doc.tags.add(*tags)

        target_ids = [str(d.id) for d in docs]
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="DocumentBulk",
            actor=user,
            details={"action": "bulk_tag", "mode": mode, "count": len(target_ids)},
            meta=meta,
        )

        transaction.on_commit(
            lambda: [publish_document_event("DOCUMENT_UPDATED", did) for did in target_ids]
        )
        return len(target_ids)

    @staticmethod
    @transaction.atomic
    def bulk_share(
        user, doc_ids: list, shared_with_user_id, shared_with_department: str, permission: str, meta=None
    ) -> int:
        docs = BulkDocumentService._get_accessible_docs(user, doc_ids)
        for doc in docs:
            if not is_document_owner_or_manager(user, doc):
                raise PermissionDenied(f"Bạn không có quyền chia sẻ tài liệu '{doc.title}'.")

        target_user = None
        if shared_with_user_id:
            target_user = User.objects.filter(id=shared_with_user_id, is_active=True).first()
            if not target_user:
                raise NotFound("Người dùng được chia sẻ không tồn tại.")

        for doc in docs:
            if target_user:
                DocumentShare.objects.update_or_create(
                    document=doc,
                    shared_with_user=target_user,
                    defaults={"permission": permission, "granted_by": user, "shared_with_department": ""},
                )
            else:
                DocumentShare.objects.update_or_create(
                    document=doc,
                    shared_with_department=shared_with_department,
                    defaults={"permission": permission, "granted_by": user, "shared_with_user": None},
                )

        target_ids = [str(d.id) for d in docs]
        AuditService.log(
            action=AuditLog.Action.SHARE,
            resource_type="DocumentBulk",
            actor=user,
            details={"count": len(target_ids), "permission": permission},
            meta=meta,
        )

        def _after_commit():
            from apps.notifications.services.notification_producer import publish_notification_event

            for did in target_ids:
                publish_document_event("DOCUMENT_UPDATED", did)
                publish_notification_event(
                    "NOTIFY_DOCUMENT_SHARED",
                    {
                        "document_id": did,
                        "actor_id": str(user.id),
                        "target_user_id": str(target_user.id) if target_user else None,
                        "target_department": shared_with_department or None,
                        "permission": permission,
                    },
                )

        transaction.on_commit(_after_commit)
        return len(target_ids)

    @staticmethod
    def build_bulk_zip(user, doc_ids: list, meta=None):
        docs = BulkDocumentService._get_accessible_docs(user, doc_ids)
        total_bytes = sum(d.file_size for d in docs)
        if total_bytes > MAX_ZIP_BYTES:
            raise ValidationError("Tổng dung lượng các file tải về vượt quá giới hạn 100MB.")

        tmp = tempfile.SpooledTemporaryFile(max_size=20 * 1024 * 1024)
        used_names = {}
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
            for doc in docs:
                if doc.file and doc.file.storage.exists(doc.file.name):
                    base_name = os.path.basename(doc.file.name)
                    count = used_names.get(base_name, 0)
                    used_names[base_name] = count + 1
                    arcname = f"{count}_{base_name}" if count > 0 else base_name
                    with doc.file.open("rb") as src, zf.open(arcname, "w") as dst:
                        shutil.copyfileobj(src, dst)

        tmp.seek(0)
        AuditService.log(
            action=AuditLog.Action.DOWNLOAD,
            resource_type="DocumentBulk",
            actor=user,
            details={"action": "bulk_zip", "count": len(docs)},
            meta=meta,
        )
        return tmp

    @staticmethod
    def export_metadata(user, doc_ids: list = None, export_format: str = "xlsx"):
        qs = DocumentService.get_queryset_for_user(user)
        if doc_ids:
            qs = qs.filter(id__in=doc_ids)
        docs = list(qs[:5000])

        headers = [
            "ID", "Tiêu đề", "Loại file", "Dung lượng (Bytes)", "Tác giả",
            "Danh mục", "Tags", "Phòng ban", "Người tải lên", "Chế độ hiển thị", "Ngày tạo",
        ]
        rows = [
            [
                str(d.id),
                d.title,
                d.file_type,
                d.file_size,
                d.author.name if d.author else "",
                d.category.name if d.category else "",
                ", ".join(t.name for t in d.tags.all()),
                d.uploaded_by.department,
                d.uploaded_by.username,
                d.get_visibility_display(),
                d.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            ]
            for d in docs
        ]

        if export_format == "csv":
            buffer = io.StringIO()
            buffer.write("\ufeff")
            writer = csv.writer(buffer)
            writer.writerow(headers)
            writer.writerows(rows)
            return buffer.getvalue().encode("utf-8"), "text/csv; charset=utf-8", "documents_export.csv"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Documents"
        ws.append(headers)
        for row in rows:
            ws.append(row)

        out = io.BytesIO()
        wb.save(out)
        out.seek(0)
        return (
            out.getvalue(),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "documents_export.xlsx",
        )