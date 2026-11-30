from rest_framework import serializers
from apps.documents.models import DocumentShare


class BulkIdsSerializer(serializers.Serializer):
    document_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        max_length=100,
    )


class BulkMoveSerializer(BulkIdsSerializer):
    category_id = serializers.UUIDField(allow_null=True, required=True)


class BulkTagSerializer(BulkIdsSerializer):
    tag_ids = serializers.ListField(child=serializers.UUIDField(), allow_empty=True)
    mode = serializers.ChoiceField(choices=["add", "replace"], default="add")


class BulkShareSerializer(BulkIdsSerializer):
    shared_with_user = serializers.UUIDField(required=False, allow_null=True)
    shared_with_department = serializers.CharField(required=False, allow_blank=True, default="")
    permission = serializers.ChoiceField(choices=DocumentShare.Permission.choices)

    def validate(self, attrs):
        user_id = attrs.get("shared_with_user")
        dept = (attrs.get("shared_with_department") or "").strip()
        if bool(user_id) == bool(dept):
            raise serializers.ValidationError(
                "Phải chọn chia sẻ cho 1 người dùng HOẶC 1 phòng ban."
            )
        attrs["shared_with_department"] = dept
        return attrs