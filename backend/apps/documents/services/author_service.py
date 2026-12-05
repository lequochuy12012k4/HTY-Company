from django.db import transaction
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Author
from .kafka_producer import publish_author_event
from .es_service import search_authors_es
<<<<<<< HEAD
from django.db.models import Count
=======

>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

class AuthorService:
    @staticmethod
    @transaction.atomic
    def create_author(serializer, user, meta=None):
        author = serializer.save()
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Author",
            resource_id=author.id,
            actor=user,
            details={"name": author.name, "department": author.department},
            meta=meta,
        )
        transaction.on_commit(lambda: publish_author_event("AUTHOR_CREATED", author.id))
        return author

    @staticmethod
    @transaction.atomic
    def update_author(serializer, user, meta=None):
        author = serializer.save()
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Author",
            resource_id=author.id,
            actor=user,
            details={"name": author.name, "department": author.department},
            meta=meta,
        )
        transaction.on_commit(lambda: publish_author_event("AUTHOR_UPDATED", author.id))
        return author

    @staticmethod
    @transaction.atomic
    def delete_author(instance: Author, user, meta=None):
        author_id = str(instance.id)
        author_name = instance.name
        affected_doc_ids = list(instance.documents.values_list("id", flat=True))

        instance.delete()
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="Author",
            resource_id=author_id,
            actor=user,
            details={"name": author_name},
            meta=meta,
        )
        transaction.on_commit(
            lambda: publish_author_event("AUTHOR_DELETED", author_id, affected_doc_ids)
        )

    @staticmethod
    def search_authors(query: str, department: str = None, page: int = 1, page_size: int = 10):
        es_hits, total = search_authors_es(
            query=query, department=department, page=page, page_size=page_size
        )
        author_ids = [hit["id"] for hit in es_hits]
        highlight_map = {hit["id"]: hit["highlight"] for hit in es_hits}

<<<<<<< HEAD
        raw_bulk = Author.objects.annotate(doc_count=Count("documents")).in_bulk(author_ids)
=======
        raw_bulk = Author.objects.in_bulk(author_ids)
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        authors_by_id = {str(k): v for k, v in raw_bulk.items()}
        ordered_authors = [authors_by_id[aid] for aid in author_ids if aid in authors_by_id]
        return ordered_authors, highlight_map, total