from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = (
            "id", "username", "fullName", "email",
            "department", "division", "role", "role_display",
            "is_active", "date_joined",
        )


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, max_length=16)

    class Meta:
        model = User
        fields = (
            "id", "username", "fullName", "email",
            "department", "division", "role", "password", "is_active",
        )

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, max_length=16, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = (
            "id","username", "fullName", "email",
            "department", "division", "role", "password", "is_active",
        )

    def update(self, instance, validated_data):
        request = self.context.get("request")
        # Chỉ Admin mới được quyền đổi role, trạng thái is_active hoặc chuyển phòng/ban của người khác
        if request and request.user.role != User.Role.ADMIN:
            validated_data.pop("role", None)
            validated_data.pop("is_active", None)

        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance