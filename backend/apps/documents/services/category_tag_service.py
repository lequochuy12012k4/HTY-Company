from django.db import transaction
<<<<<<< HEAD
from core.cache import CacheService
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Category, Document, Tag
=======
from apps.audit.models import AuditLog
from apps.audit.services.audit_service import AuditService
from apps.documents.models import Category, Tag, Document
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from .kafka_producer import publish_metadata_reindex_event


class CategoryService:
    @staticmethod
    def build_tree():
<<<<<<< HEAD
=======
        """Dựng cây danh mục phân cấp chỉ với 1 lần query SQL"""
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        categories = list(Category.objects.all())
        nodes = {
            str(c.id): {
                "id": str(c.id),
                "name": c.name,
                "slug": c.slug,
                "description": c.description,
                "parent": str(c.parent_id) if c.parent_id else None,
                "children": [],
            }
            for c in categories
        }
        tree = []
        for c in categories:
            node = nodes[str(c.id)]
            if c.parent_id and str(c.parent_id) in nodes:
                nodes[str(c.parent_id)]["children"].append(node)
            else:
                tree.append(node)
        return tree

    @staticmethod
    def get_descendant_ids(category_id: str) -> list[str]:
<<<<<<< HEAD
=======
        """Lấy toàn bộ ID của danh mục cha và mọi danh mục con/cháu bên dưới"""
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        categories = list(Category.objects.values_list("id", "parent_id"))
        children_map = {}
        for cid, pid in categories:
            if pid:
                children_map.setdefault(str(pid), []).append(str(cid))

        result = []
        stack = [str(category_id)]
        visited = set()
        while stack:
            curr = stack.pop()
            if curr in visited:
                continue
            visited.add(curr)
            result.append(curr)
            stack.extend(children_map.get(curr, []))
        return result

    @staticmethod
    @transaction.atomic
    def create_category(serializer, user, meta=None):
        cat = serializer.save()
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Category",
            resource_id=cat.id,
            actor=user,
            details={"name": cat.name},
            meta=meta,
        )
<<<<<<< HEAD
        transaction.on_commit(lambda: CacheService.delete("categories_tree"))
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return cat

    @staticmethod
    @transaction.atomic
    def update_category(serializer, user, meta=None):
        cat = serializer.save()
        affected_doc_ids = list(cat.documents.values_list("id", flat=True))
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Category",
            resource_id=cat.id,
            actor=user,
            details={"name": cat.name},
            meta=meta,
        )
<<<<<<< HEAD

        def _after_commit():
            CacheService.delete("categories_tree")
            publish_metadata_reindex_event("CATEGORY_UPDATED", affected_doc_ids)

        transaction.on_commit(_after_commit)
=======
        transaction.on_commit(
            lambda: publish_metadata_reindex_event("CATEGORY_UPDATED", affected_doc_ids)
        )
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return cat

    @staticmethod
    @transaction.atomic
    def delete_category(instance: Category, user, meta=None):
        cat_id = str(instance.id)
        cat_name = instance.name
        descendant_ids = CategoryService.get_descendant_ids(cat_id)
        affected_doc_ids = list(
            Document.objects.filter(category_id__in=descendant_ids).values_list("id", flat=True)
        )
        instance.delete()
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="Category",
            resource_id=cat_id,
            actor=user,
            details={"name": cat_name},
            meta=meta,
        )
<<<<<<< HEAD

        def _after_commit():
            CacheService.delete("categories_tree")
            publish_metadata_reindex_event("CATEGORY_DELETED", affected_doc_ids)

        transaction.on_commit(_after_commit)
=======
        transaction.on_commit(
            lambda: publish_metadata_reindex_event("CATEGORY_DELETED", affected_doc_ids)
        )
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9


class TagService:
    @staticmethod
    @transaction.atomic
    def create_tag(serializer, user, meta=None):
        tag = serializer.save()
        AuditService.log(
            action=AuditLog.Action.CREATE,
            resource_type="Tag",
            resource_id=tag.id,
            actor=user,
            details={"name": tag.name},
            meta=meta,
        )
        return tag

    @staticmethod
    @transaction.atomic
    def update_tag(serializer, user, meta=None):
        tag = serializer.save()
        affected_doc_ids = list(tag.documents.values_list("id", flat=True))
        AuditService.log(
            action=AuditLog.Action.UPDATE,
            resource_type="Tag",
            resource_id=tag.id,
            actor=user,
            details={"name": tag.name},
            meta=meta,
        )
        transaction.on_commit(
            lambda: publish_metadata_reindex_event("TAG_UPDATED", affected_doc_ids)
        )
        return tag

    @staticmethod
    @transaction.atomic
    def delete_tag(instance: Tag, user, meta=None):
        tag_id = str(instance.id)
        tag_name = instance.name
        affected_doc_ids = list(instance.documents.values_list("id", flat=True))
        instance.delete()
        AuditService.log(
            action=AuditLog.Action.DELETE,
            resource_type="Tag",
            resource_id=tag_id,
            actor=user,
            details={"name": tag_name},
            meta=meta,
        )
        transaction.on_commit(
            lambda: publish_metadata_reindex_event("TAG_DELETED", affected_doc_ids)
        )