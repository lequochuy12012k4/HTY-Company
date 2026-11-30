from rest_framework import serializers
from apps.documents.models import Tag


class TagSerializer(serializers.ModelSerializer):
    document_count = serializers.IntegerField(source="documents.count", read_only=True)

    class Meta:
        model = Tag
        fields = ("id", "name", "slug", "document_count", "created_at")
        read_only_fields = ("id", "slug", "created_at")