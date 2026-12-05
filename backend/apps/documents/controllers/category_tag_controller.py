<<<<<<< HEAD
from django.db.models import Count
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from core.cache import CacheService
=======
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from core.utils import get_client_meta
from apps.documents.models import Category, Tag
from apps.documents.permissions.document_permissions import CanManageAuthor
from apps.documents.serializers.category_serializer import CategorySerializer
from apps.documents.serializers.tag_serializer import TagSerializer
from apps.documents.services.category_tag_service import CategoryService, TagService


<<<<<<< HEAD
@extend_schema(tags=["Categories & Tags"])
class CategoryController(viewsets.ModelViewSet):
    queryset = Category.objects.select_related("parent").annotate(doc_count=Count("documents")).all()
=======
class CategoryController(viewsets.ModelViewSet):
    queryset = Category.objects.select_related("parent").all()
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    serializer_class = CategorySerializer
    permission_classes = [CanManageAuthor]

    def perform_create(self, serializer):
        CategoryService.create_category(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        CategoryService.update_category(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_destroy(self, instance):
        CategoryService.delete_category(instance, self.request.user, meta=get_client_meta(self.request))

<<<<<<< HEAD
    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    @action(detail=False, methods=["get"])
    def tree(self, request):
        cached = CacheService.get("categories_tree")
        if cached is not None:
            return Response(cached)

        tree_data = CategoryService.build_tree()
        CacheService.set("categories_tree", tree_data, ttl=600)
        return Response(tree_data)


@extend_schema(tags=["Categories & Tags"])
class TagController(viewsets.ModelViewSet):
    queryset = Tag.objects.annotate(doc_count=Count("documents")).all()
=======
    @action(detail=False, methods=["get"])
    def tree(self, request):
        """Trả về cây danh mục lồng nhau (Nested Categories)"""
        return Response(CategoryService.build_tree())


class TagController(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    serializer_class = TagSerializer
    permission_classes = [CanManageAuthor]

    def perform_create(self, serializer):
        TagService.create_tag(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        TagService.update_tag(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_destroy(self, instance):
        TagService.delete_tag(instance, self.request.user, meta=get_client_meta(self.request))