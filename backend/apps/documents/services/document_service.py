from django.db import transaction
from django.db.models import Exists, OuterRef
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Document, Favorite
from .kafka_producer import publish_document_event
from .es_service import search_documents_es
from rest_framework.exceptions import NotFound
import os

class DocumentService:
    @staticmethod
    def get_queryset_for_user(user):
        fav_subquery = Favorite.objects.filter(user=user, document=OuterRef("pk"))
        return (
            Document.objects.select_related("author", "uploaded_by")
            .annotate(is_favorited_annotated=Exists(fav_subquery))
        )

    @staticmethod
    @transaction.atomic
    def create_document(serializer, user, meta=None):
        doc = serializer.save(uploaded_by=user)
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Document",
            resource_id=doc.id,
            actor=user,
            details={"title": doc.title, "file_type": doc.file_type, "file_size": doc.file_size},
            meta=meta,
        )
        transaction.on_commit(lambda: publish_document_event("DOCUMENT_CREATED", doc.id))
        return doc

    @staticmethod
    @transaction.atomic
    def update_document(serializer, user, meta=None):
        doc = serializer.save()
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Document",
            resource_id=doc.id,
            actor=user,
            details={"title": doc.title},
            meta=meta,
        )
        transaction.on_commit(lambda: publish_document_event("DOCUMENT_UPDATED", doc.id))
        return doc

    @staticmethod
    @transaction.atomic
    def delete_document(instance, user, meta=None):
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
    def toggle_favorite(user, document, meta=None):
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
    def search_documents(
        user,
        query: str,
        file_type: str = None,
        author_id: str = None,
        page: int = 1,
        page_size: int = 10,
    ):
        es_hits, total = search_documents_es(
            query=query, file_type=file_type, author_id=author_id, page=page, page_size=page_size
        )
        doc_ids = [hit["id"] for hit in es_hits]
        highlight_map = {hit["id"]: hit["highlight"] for hit in es_hits}

        raw_bulk = DocumentService.get_queryset_for_user(user).in_bulk(doc_ids)
        docs_by_id = {str(k): v for k, v in raw_bulk.items()}
        ordered_docs = [docs_by_id[doc_id] for doc_id in doc_ids if doc_id in docs_by_id]
        return ordered_docs, highlight_map, total

    @staticmethod
    def get_download_info(doc: Document, user, meta=None):
        if not doc.file or not os.path.exists(doc.file.path):
            raise NotFound("File tài liệu không tồn tại trên hệ thống.")

        AuditService.log(
            action=AuditLog.Action.DOWNLOAD,
            resource_type="Document",
            resource_id=doc.id,
            actor=user,
            details={"title": doc.title, "file_name": os.path.basename(doc.file.name)},
            meta=meta,
        )
        return doc.file.path, os.path.basename(doc.file.name)