from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers
from apps.documents.models import DocumentShare, DocumentComment, PublicShareLink

User = get_user_model()


class DocumentShareSerializer(serializers.ModelSerializer):
    shared_with_email = serializers.EmailField(required=False, allow_blank=True, write_only=True)
    shared_with_username = serializers.CharField(source="shared_with_user.username", read_only=True)
    shared_with_fullName = serializers.CharField(source="shared_with_user.fullName", read_only=True)
    shared_with_user_email = serializers.EmailField(source="shared_with_user.email", read_only=True)
    granted_by_username = serializers.CharField(source="granted_by.username", read_only=True)

    class Meta:
        model = DocumentShare
        fields = (
            "id", "document", "shared_with_user", "shared_with_email",
            "shared_with_username", "shared_with_fullName", "shared_with_user_email",
            "shared_with_department", "permission", "granted_by", "granted_by_username",
            "created_at", "updated_at",
        )
        read_only_fields = ("id", "document", "granted_by", "created_at", "updated_at")

    def validate(self, attrs):
        # Nếu đang PATCH chỉ đổi permission trên bản ghi có sẵn
        if self.instance and not any(
            k in attrs for k in ("shared_with_user", "shared_with_email", "shared_with_department")
        ):
            return attrs

        raw_email = (attrs.pop("shared_with_email", "") or "").strip()
        user = attrs.get("shared_with_user")
        dept = (attrs.get("shared_with_department") or "").strip()

        provided_count = sum([bool(user), bool(raw_email), bool(dept)])
        if provided_count != 1:
            raise serializers.ValidationError(
                "Vui lòng nhập Email người nhận HOẶC chọn 1 Phòng ban."
            )

        if raw_email:
            target = User.objects.filter(email__iexact=raw_email, is_active=True).first()
            if not target:
                raise serializers.ValidationError(
                    {"shared_with_email": "Không tìm thấy nhân viên đang hoạt động với email này."}
                )
            user = target
            attrs["shared_with_user"] = target

        request = self.context.get("request")
        if user and request and user.id == request.user.id:
            raise serializers.ValidationError(
                {"shared_with_email": "Bạn đã là chủ sở hữu tài liệu này."}
            )

        attrs["shared_with_department"] = dept
        return attrs

class DocumentCommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    fullName = serializers.CharField(source="user.fullName", read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = DocumentComment
        fields = (
            "id", "document", "user", "username", "fullName",
            "parent", "content", "replies", "created_at", "updated_at",
        )
        read_only_fields = ("id", "document", "user", "created_at", "updated_at")

    def get_replies(self, obj) -> list[dict]:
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

    def get_has_password(self, obj) -> bool:
        return bool(obj.password_hash)

    def get_share_url(self, obj) -> str:
        request = self.context.get("request")
        path = f"/api/v1/public/share/{obj.token}"
        return request.build_absolute_uri(path) if request else path


class PublicShareCreateSerializer(serializers.Serializer):
    expires_at = serializers.DateTimeField()
    password = serializers.CharField(required=False, allow_blank=True, write_only=True)
    max_downloads = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate_expires_at(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("Thời gian hết hạn phải ở trong tương lai.")
        return value