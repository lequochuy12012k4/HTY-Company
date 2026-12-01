from rest_framework import serializers
from apps.documents.models import DocumentShare
from django.contrib.auth import get_user_model

User = get_user_model()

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
    shared_with_email = serializers.EmailField(required=False, allow_blank=True)
    shared_with_department = serializers.CharField(required=False, allow_blank=True, default="")
    permission = serializers.ChoiceField(choices=DocumentShare.Permission.choices)

    def validate(self, attrs):
        user_id = attrs.get("shared_with_user")
        raw_email = (attrs.pop("shared_with_email", "") or "").strip()
        dept = (attrs.get("shared_with_department") or "").strip()

        if sum([bool(user_id), bool(raw_email), bool(dept)]) != 1:
            raise serializers.ValidationError(
                "Vui lòng nhập Email người nhận HOẶC chọn 1 Phòng ban."
            )

        if raw_email:
            target = User.objects.filter(email__iexact=raw_email, is_active=True).first()
            if not target:
                raise serializers.ValidationError(
                    {"shared_with_email": "Không tìm thấy nhân viên đang hoạt động với email này."}
                )
            attrs["shared_with_user"] = target.id

        attrs["shared_with_department"] = dept
        return attrs