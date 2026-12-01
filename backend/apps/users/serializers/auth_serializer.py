import re
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from apps.users.services.department_service import DepartmentService

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                message="Tên người dùng đã tồn tại.",
            )
        ],
        error_messages={
            "blank": "Tên người dùng không được để trống.",
            "required": "Vui lòng nhập tên người dùng.",
        },
    )
    full_name = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=150,
        error_messages={
            "blank": "Họ và tên không được để trống.",
            "required": "Vui lòng nhập họ và tên.",
        },
    )
    email = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                lookup="iexact",
                message="Email này đã được sử dụng.",
            )
        ],
        error_messages={
            "blank": "Email không được để trống.",
            "required": "Vui lòng nhập email.",
            "invalid": "Định dạng email không hợp lệ.",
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
    password = serializers.CharField(
        write_only=True,
        error_messages={
            "blank": "Mật khẩu không được để trống.",
            "required": "Vui lòng nhập mật khẩu.",
        },
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "full_name",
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

    def validate_full_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Họ và tên không được để trống.")
        return value

    def validate_email(self, value):
        return value.strip().lower()

    def validate(self, attrs):
        dept = attrs.get("department", "").strip()
        div = attrs.get("division", "").strip()
        dept_map = DepartmentService.get_department_divisions_map()

        if dept not in dept_map:
            raise serializers.ValidationError({"department": f"Phòng '{dept}' không tồn tại."})
        if div not in dept_map[dept]:
            raise serializers.ValidationError(
                {"division": f"Ban '{div}' không thuộc phòng '{dept}'."}
            )

        temp_user = User(
            username=attrs.get("username", ""),
            full_name=attrs.get("full_name", ""),
            email=attrs.get("email", ""),
        )
        try:
            validate_password(attrs["password"], user=temp_user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})

        attrs["department"] = dept
        attrs["division"] = div
        return attrs

    def create(self, validated_data):
        # Luôn ép mặc định là Nhân viên (STAFF) khi tự đăng ký
        validated_data["role"] = User.Role.STAFF
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(
        error_messages={
            "blank": "Vui lòng nhập tên người dùng.",
            "required": "Vui lòng nhập tên người dùng.",
        }
    )
    password = serializers.CharField(
        write_only=True,
        error_messages={
            "blank": "Vui lòng nhập mật khẩu.",
            "required": "Vui lòng nhập mật khẩu.",
        },
    )