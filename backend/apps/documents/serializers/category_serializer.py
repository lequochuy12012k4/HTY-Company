from rest_framework import serializers
from apps.documents.models import Category


class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source="parent.name", read_only=True)
    document_count = serializers.IntegerField(source="documents.count", read_only=True)

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "parent", "parent_name", "description", "document_count", "created_at")
        read_only_fields = ("id", "slug", "created_at")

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