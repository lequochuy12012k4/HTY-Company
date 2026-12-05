from rest_framework import serializers
from apps.documents.models import Author


class AuthorSerializer(serializers.ModelSerializer):
    document_count = serializers.SerializerMethodField()

    def get_document_count(self, obj) -> int:
        if hasattr(obj, "doc_count"):
            return obj.doc_count
        return obj.documents.count()

    class Meta:
        model = Author
        fields = ("id", "name", "email", "department", "bio", "document_count", "created_at")
        read_only_fields = ("id", "created_at")