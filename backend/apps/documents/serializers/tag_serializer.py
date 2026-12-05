from rest_framework import serializers
from apps.documents.models import Tag


class TagSerializer(serializers.ModelSerializer):
    document_count = serializers.SerializerMethodField()

    def get_document_count(self, obj) -> int:
        if hasattr(obj, "doc_count"):
            return obj.doc_count
        return obj.documents.count()

    class Meta:
        model = Tag
        fields = ("id", "name", "slug", "document_count", "created_at")
        read_only_fields = ("id", "slug", "created_at")