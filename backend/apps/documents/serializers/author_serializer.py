from rest_framework import serializers
from apps.documents.models import Author


class AuthorSerializer(serializers.ModelSerializer):
    document_count = serializers.IntegerField(source="documents.count", read_only=True)

    class Meta:
        model = Author
        fields = ("id", "name", "email", "department", "bio", "document_count", "created_at")
        read_only_fields = ("id", "created_at")