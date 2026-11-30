from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers
from apps.documents.models import DocumentShare, DocumentComment, PublicShareLink

User = get_user_model()


class DocumentShareSerializer(serializers.ModelSerializer):
    shared_with_username = serializers.CharField(source="shared_with_user.username", read_only=True)
    shared_with_full_name = serializers.CharField(source="shared_with_user.full_name", read_only=True)
    granted_by_username = serializers.CharField(source="granted_by.username", read_only=True)

    class Meta:
        model = DocumentShare
        fields = (
            "id", "document", "shared_with_user", "shared_with_username", "shared_with_full_name",
            "shared_with_department", "permission", "granted_by", "granted_by_username",
            "created_at", "updated_at",
        )
        read_only_fields = ("id", "document", "granted_by", "created_at", "updated_at")

    def validate(self, attrs):
        user = attrs.get("shared_with_user")
        dept = (attrs.get("shared_with_department") or "").strip()

        if self.instance:
            user = attrs.get("shared_with_user", self.instance.shared_with_user)
            dept = (attrs.get("shared_with_department", self.instance.shared_with_department) or "").strip()

        if bool(user) == bool(dept):
            raise serializers.ValidationError(
                "Phải chọn chia sẻ cho 1 người dùng HOẶC 1 phòng ban (không chọn cả hai hoặc bỏ trống)."
            )
        attrs["shared_with_department"] = dept
        return attrs


class DocumentCommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = DocumentComment
        fields = (
            "id", "document", "user", "username", "full_name",
            "parent", "content", "replies", "created_at", "updated_at",
        )
        read_only_fields = ("id", "document", "user", "created_at", "updated_at")

    def get_replies(self, obj):
        if obj.parent_id is not None:
            return []
        qs = obj.replies.select_related("user").all()
        return DocumentCommentSerializer(qs, many=True).data


class PublicShareLinkSerializer(serializers.ModelSerializer):
    has_password = serializers.SerializerMethodField()
    share_url = serializers.SerializerMethodField()
    created_by_username = serializers.CharField(source="created_by.username", read_only=True)

    class Meta:
        model = PublicShareLink
        fields = (
            "id", "document", "token", "share_url", "has_password",
            "expires_at", "max_downloads", "download_count",
            "is_active", "created_by", "created_by_username", "created_at",
        )

    def get_has_password(self, obj):
        return bool(obj.password_hash)

    def get_share_url(self, obj):
        request = self.context.get("request")
        path = f"/api/public/share/{obj.token}"
        return request.build_absolute_uri(path) if request else path


class PublicShareCreateSerializer(serializers.Serializer):
    expires_at = serializers.DateTimeField()
    password = serializers.CharField(required=False, allow_blank=True, write_only=True)
    max_downloads = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate_expires_at(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("Thời gian hết hạn phải ở trong tương lai.")
        return value