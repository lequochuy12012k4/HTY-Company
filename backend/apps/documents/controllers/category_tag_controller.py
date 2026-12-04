from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.utils import get_client_meta
from apps.documents.models import Category, Tag
from apps.documents.permissions.document_permissions import CanManageAuthor
from apps.documents.serializers.category_serializer import CategorySerializer
from apps.documents.serializers.tag_serializer import TagSerializer
from apps.documents.services.category_tag_service import CategoryService, TagService


class CategoryController(viewsets.ModelViewSet):
    queryset = Category.objects.select_related("parent").all()
    serializer_class = CategorySerializer
    permission_classes = [CanManageAuthor]

    def perform_create(self, serializer):
        CategoryService.create_category(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        CategoryService.update_category(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_destroy(self, instance):
        CategoryService.delete_category(instance, self.request.user, meta=get_client_meta(self.request))

    @action(detail=False, methods=["get"])
    def tree(self, request):
        """Trả về cây danh mục lồng nhau (Nested Categories)"""
        return Response(CategoryService.build_tree())


class TagController(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [CanManageAuthor]

    def perform_create(self, serializer):
        TagService.create_tag(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        TagService.update_tag(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_destroy(self, instance):
        TagService.delete_tag(instance, self.request.user, meta=get_client_meta(self.request))