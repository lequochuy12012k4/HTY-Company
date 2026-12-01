import re
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from apps.users.services.department_service import DepartmentService

User = get_user_model()


def _validate_dept_and_div(dept: str, div: str):
    dept = (dept or "").strip()
    div = (div or "").strip()
    if not dept:
        return dept, div

    dept_map = DepartmentService.get_department_divisions_map()
    if dept in dept_map and dept_map[dept] and div and div not in dept_map[dept]:
        raise serializers.ValidationError(
            {"division": f"Ban '{div}' không thuộc phòng '{dept}'."}
        )
    return dept, div


class UserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "fullName",
            "email",
            "department",
            "division",
            "role",
            "role_display",
            "is_active",
            "date_joined",
        )


class UserCreateSerializer(serializers.ModelSerializer):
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
    fullName = serializers.CharField(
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
            "fullName",
            "email",
            "department",
            "division",
            "role",
            "password",
            "is_active",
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

    def validate_email(self, value):
        return value.strip().lower()

    def validate(self, attrs):
        dept, div = _validate_dept_and_div(
            attrs.get("department", ""), attrs.get("division", "")
        )
        attrs["department"] = dept
        attrs["division"] = div

        # Áp dụng đúng bộ StrongPasswordValidator giống RegisterSerializer
        temp_user = User(
            username=attrs.get("username", ""),
            fullName=attrs.get("fullName", ""),
            email=attrs.get("email", ""),
        )
        try:
            validate_password(attrs["password"], user=temp_user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})

        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = (
            "username",
            "fullName",
            "email",
            "department",
            "division",
            "role",
            "password",
            "is_active",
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

    def validate_email(self, value):
        email = value.strip().lower()
        qs = User.objects.filter(email__iexact=email)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Email này đã được sử dụng.")
        return email

    def validate(self, attrs):
        dept, div = _validate_dept_and_div(
            attrs.get("department", self.instance.department),
            attrs.get("division", self.instance.division),
        )
        if "department" in attrs:
            attrs["department"] = dept
        if "division" in attrs:
            attrs["division"] = div

        password = attrs.get("password")
        if password:
            temp_user = User(
                username=attrs.get("username", self.instance.username),
                fullName=attrs.get("fullName", self.instance.fullName),
                email=attrs.get("email", self.instance.email),
            )
            try:
                validate_password(password, user=temp_user)
            except DjangoValidationError as e:
                raise serializers.ValidationError({"password": list(e.messages)})

        return attrs

    def update(self, instance, validated_data):
        request = self.context.get("request")
        if request and request.user.role != User.Role.ADMIN:
            validated_data.pop("role", None)
            validated_data.pop("department", None)
            if request.user.id == instance.id:
                validated_data.pop("is_active", None)

        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance