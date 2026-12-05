from rest_framework import serializers
from apps.documents.models import Category


class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source="parent.name", read_only=True)
<<<<<<< HEAD
    document_count = serializers.SerializerMethodField()
=======
    document_count = serializers.IntegerField(source="documents.count", read_only=True)
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "parent", "parent_name", "description", "document_count", "created_at")
        read_only_fields = ("id", "slug", "created_at")

<<<<<<< HEAD
    def get_document_count(self, obj) -> int:
        if hasattr(obj, "doc_count"):
            return obj.doc_count
        return obj.documents.count()

=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def validate_parent(self, value):
        if self.instance and value:
            if value.id == self.instance.id:
                raise serializers.ValidationError("Danh mục không thể làm danh mục cha của chính nó.")
            # Chống vòng lặp cha-con (A -> B -> A)
            curr = value.parent
            while curr is not None:
                if curr.id == self.instance.id:
                    raise serializers.ValidationError("Không thể chọn danh mục con làm danh mục cha.")
                curr = curr.parent
        return value