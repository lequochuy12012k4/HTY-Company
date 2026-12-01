import re
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from apps.users.services.user_service import DEPARTMENT_DIVISIONS_MAP

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        error_messages={
            "blank": "Mật khẩu không được để trống.",
            "required": "Vui lòng nhập mật khẩu.",
        },
    )
    department = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=100,
        error_messages={
            "blank": "Vui lòng chọn Phòng.",
            "required": "Vui lòng chọn Phòng.",
        },
    )
    division = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=100,
        error_messages={
            "blank": "Vui lòng chọn Ban.",
            "required": "Vui lòng chọn Ban.",
        },
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "fullName",
            "email",
            "department",
            "division",
            "password",
        )

    def validate_username(self, value):
        value = value.strip()
        if len(value) < 4 or len(value) > 50:
            raise serializers.ValidationError("Tên người dùng phải từ 4 đến 50 ký tự.")
        if not re.match(r"^[A-Za-z0-9_.-]+$", value):
            raise serializers.ValidationError(
                "Tên người dùng chỉ được chứa chữ cái không dấu, số và các ký tự _ . -"
            )
        return value

    def validate(self, attrs):
        temp_user = User(
            username=attrs.get("username", ""),
            fullName=attrs.get("fullName", ""),
            email=attrs.get("email", ""),
        )
        dept = attrs.get("department", "").strip()
        div = attrs.get("division", "").strip()
        if dept in DEPARTMENT_DIVISIONS_MAP and div not in DEPARTMENT_DIVISIONS_MAP[dept]:
            raise serializers.ValidationError(
                {"division": f"Ban '{div}' không thuộc phòng '{dept}'."}
            )
        try:
            validate_password(attrs["password"], user=temp_user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})
        return attrs

    def create(self, validated_data):
        # Luôn ép mặc định là Nhân viên (STAFF) khi tự đăng ký
        validated_data["role"] = User.Role.STAFF
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)