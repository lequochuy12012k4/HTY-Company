<<<<<<< HEAD
from drf_spectacular.types import OpenApiTypes
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

<<<<<<< HEAD
from core.cache import CacheService
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from core.utils import get_client_meta
from apps.users.models import User
from apps.users.permissions.role_permissions import (
    CanAccessOrModifyUser,
    IsAdminOrManager,
    IsAdminRole,
)
from apps.users.serializers.user_serializer import (
    UserCreateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from apps.users.services.department_service import DepartmentService
from apps.users.services.user_service import UserService


@extend_schema(tags=["Users"])
class UserController(viewsets.ModelViewSet):
    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return User.objects.none()
        return UserService.get_filtered_users(self.request.user, self.request.query_params)

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        if self.action in ("update", "partial_update"):
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            return [IsAdminRole()]
        if self.action == "list":
            return [IsAdminOrManager()]
        if self.action == "options":
            return [permissions.AllowAny()]
        if self.action == "me":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), CanAccessOrModifyUser()]

    def perform_create(self, serializer):
        UserService.create_user(serializer, actor=self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        UserService.update_user(serializer, actor=self.request.user, meta=get_client_meta(self.request))

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.id == request.user.id:
            return Response(
                {"detail": "Không thể tự xóa tài khoản Admin đang đăng nhập."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        UserService.delete_user(instance, actor=request.user, meta=get_client_meta(request))
        return Response({"message": "Đã xóa người dùng thành công"}, status=status.HTTP_200_OK)

    @extend_schema(methods=["GET"], responses={200: UserSerializer})
    @extend_schema(methods=["PATCH"], request=UserUpdateSerializer, responses={200: UserSerializer})
    @action(detail=False, methods=["get", "patch"])
    def me(self, request):
        if request.method == "GET":
            return Response(UserSerializer(request.user).data)
        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        UserService.update_user(serializer, actor=request.user, meta=get_client_meta(request))
        return Response(UserSerializer(request.user).data)

<<<<<<< HEAD
    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    @action(detail=False, methods=["get"])
    def options(self, request):
        cached = CacheService.get("users_options")
        if cached is not None:
            return Response(cached)

        dept_map = DepartmentService.get_department_divisions_map()
        data = {
            "departments": list(dept_map.keys()),
            "divisions": [d for sub in dept_map.values() for d in sub],
            "department_divisions": dept_map,
            "roles": [{"value": choice[0], "label": choice[1]} for choice in User.Role.choices],
        }
        CacheService.set("users_options", data, ttl=600)
        return Response(data)
=======
    @extend_schema(responses={200: dict})
    @action(detail=False, methods=["get"])
    def options(self, request):
        dept_map = DepartmentService.get_department_divisions_map()
        depts = list(dept_map.keys())
        divs = [d for sub in dept_map.values() for d in sub]
        return Response({
            "departments": depts,
            "divisions": divs,
            "department_divisions": dept_map,
            "roles": [{"value": choice[0], "label": choice[1]} for choice in User.Role.choices],
        })
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
