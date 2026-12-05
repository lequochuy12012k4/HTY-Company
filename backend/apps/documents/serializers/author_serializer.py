from rest_framework import serializers
from apps.documents.models import Author


class AuthorSerializer(serializers.ModelSerializer):
<<<<<<< HEAD
    document_count = serializers.SerializerMethodField()

    def get_document_count(self, obj) -> int:
        if hasattr(obj, "doc_count"):
            return obj.doc_count
        return obj.documents.count()
=======
    document_count = serializers.IntegerField(source="documents.count", read_only=True)
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    class Meta:
        model = Author
        fields = ("id", "name", "email", "department", "bio", "document_count", "created_at")
        read_only_fields = ("id", "created_at")