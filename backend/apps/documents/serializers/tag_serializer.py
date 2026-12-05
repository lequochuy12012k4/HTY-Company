from rest_framework import serializers
from apps.documents.models import Tag


class TagSerializer(serializers.ModelSerializer):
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
        model = Tag
        fields = ("id", "name", "slug", "document_count", "created_at")
        read_only_fields = ("id", "slug", "created_at")