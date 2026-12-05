import os
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from rest_framework.exceptions import NotFound

from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Document, DocumentShare, Favorite
from apps.users.models import User
from .category_tag_service import CategoryService
from .es_service import search_documents_es
from .kafka_producer import publish_document_event
<<<<<<< HEAD
from core.idempotency import ConflictError
=======

>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

class DocumentService:
    @staticmethod
    def get_queryset_for_user(user):
        fav_subquery = Favorite.objects.filter(user=user, document=OuterRef("pk"))
<<<<<<< HEAD

        editor_q = Q(document=OuterRef("pk"), permission=DocumentShare.Permission.EDITOR)
        if user.department:
            editor_q &= Q(shared_with_user=user) | Q(shared_with_department=user.department)
        else:
            editor_q &= Q(shared_with_user=user)
        editor_subquery = DocumentShare.objects.filter(editor_q)

        qs = (
            Document.objects.select_related("author", "uploaded_by", "category")
            .prefetch_related("tags", "shares")
            .annotate(
                is_favorited_annotated=Exists(fav_subquery),
                has_editor_share_annotated=Exists(editor_subquery),
            )
=======
        qs = (
            Document.objects.select_related("author", "uploaded_by", "category")
            .prefetch_related("tags", "shares")
            .annotate(is_favorited_annotated=Exists(fav_subquery))
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        )

        if user.role == User.Role.ADMIN:
            return qs

        shared_user_subq = DocumentShare.objects.filter(
            document=OuterRef("pk"), shared_with_user=user
        )
        visibility_q = (
            Q(visibility=Document.Visibility.PUBLIC)
            | Q(uploaded_by=user)
            | Q(Exists(shared_user_subq))
        )

        if user.department:
            shared_dept_subq = DocumentShare.objects.filter(
                document=OuterRef("pk"), shared_with_department=user.department
            )
            visibility_q |= (
                Q(visibility=Document.Visibility.DEPARTMENT)
                & Q(uploaded_by__department=user.department)
            ) | Q(Exists(shared_dept_subq))

        return qs.filter(visibility_q)

    @staticmethod
    @transaction.atomic
    def create_document(serializer, user, meta=None):
        doc = serializer.save(uploaded_by=user)
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Document",
            resource_id=doc.id,
            actor=user,
            details={
                "title": doc.title,
                "file_type": doc.file_type,
                "file_size": doc.file_size,
                "visibility": doc.visibility,
            },
            meta=meta,
        )

        def _after_commit():
            from apps.notifications.services.notification_producer import (
                publish_notification_event,
            )

            publish_document_event("DOCUMENT_CREATED", doc.id)
            publish_notification_event(
                "NOTIFY_DOCUMENT_NEW",
                {"document_id": str(doc.id), "actor_id": str(user.id)},
            )

        transaction.on_commit(_after_commit)
        return doc

    @staticmethod
    @transaction.atomic
<<<<<<< HEAD
    def update_document(serializer, user, expected_version=None, meta=None):
        locked_doc = Document.objects.select_for_update().get(id=serializer.instance.id)
        if expected_version is not None and locked_doc.version != expected_version:
            raise ConflictError(
                "Tài liệu vừa được người khác cập nhật. Vui lòng tải lại trang trước khi lưu!"
            )

        doc = serializer.save(version=locked_doc.version + 1)
=======
    def update_document(serializer, user, meta=None):
        doc = serializer.save()
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Document",
            resource_id=doc.id,
            actor=user,
<<<<<<< HEAD
            details={"title": doc.title, "visibility": doc.visibility, "version": doc.version},
=======
            details={"title": doc.title, "visibility": doc.visibility},
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
            meta=meta,
        )
        transaction.on_commit(lambda: publish_document_event("DOCUMENT_UPDATED", doc.id))
        return doc

    @staticmethod
    @transaction.atomic
    def delete_document(instance: Document, user, meta=None):
        doc_id = str(instance.id)
        title = instance.title
        file_field = instance.file

        instance.delete()
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="Document",
            resource_id=doc_id,
            actor=user,
            details={"title": title},
            meta=meta,
        )

        def _after_commit():
            publish_document_event("DOCUMENT_DELETED", doc_id)
            if file_field:
                file_field.delete(save=False)

        transaction.on_commit(_after_commit)

    @staticmethod
    @transaction.atomic
    def toggle_favorite(user, document: Document, meta=None) -> bool:
        fav, created = Favorite.objects.get_or_create(user=user, document=document)
        if not created:
            fav.delete()
            is_fav = False
        else:
            is_fav = True

        AuditService.log(
            action=AuditLog.Action.FAVORITE,
            resource_type="Document",
            resource_id=document.id,
            actor=user,
            details={"is_favorited": is_fav, "title": document.title},
            meta=meta,
        )
        return is_fav

    @staticmethod
    def get_download_info(doc: Document, user, meta=None):
        if not doc.file or not doc.file.storage.exists(doc.file.name):
            raise NotFound("File tài liệu không tồn tại trên hệ thống.")

        AuditService.log(
            action=AuditLog.Action.DOWNLOAD,
            resource_type="Document",
            resource_id=doc.id,
            actor=user,
            details={"title": doc.title, "file_name": os.path.basename(doc.file.name)},
            meta=meta,
        )
        return doc.file.open("rb"), os.path.basename(doc.file.name)

    @staticmethod
    def search_documents(
        user,
        query: str = "",
        search_mode: str = "smart",
        file_types: list = None,
        author_id: str = None,
        department: str = None,
        category_id: str = None,
        tag_ids: list = None,
        created_from: str = None,
        created_to: str = None,
        updated_from: str = None,
        updated_to: str = None,
        min_size: int = None,
        max_size: int = None,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 10,
    ):
        category_ids = CategoryService.get_descendant_ids(category_id) if category_id else None

        es_hits, total = search_documents_es(
            query=query,
            search_mode=search_mode,
            file_types=file_types,
            author_id=author_id,
            department=department,
            category_ids=category_ids,
            tag_ids=tag_ids,
            created_from=created_from,
            created_to=created_to,
            updated_from=updated_from,
            updated_to=updated_to,
            min_size=min_size,
            max_size=max_size,
            sort_by=sort_by,
            page=page,
            page_size=page_size,
            current_user=user,
        )
        doc_ids = [hit["id"] for hit in es_hits]
        highlight_map = {hit["id"]: hit["highlight"] for hit in es_hits}

        raw_bulk = DocumentService.get_queryset_for_user(user).in_bulk(doc_ids)
        docs_by_id = {str(k): v for k, v in raw_bulk.items()}
        ordered_docs = [docs_by_id[doc_id] for doc_id in doc_ids if doc_id in docs_by_id]
        return ordered_docs, highlight_map, total