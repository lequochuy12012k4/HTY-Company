from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from core.utils import get_client_meta
from apps.users.models import User
from apps.users.serializers.user_serializer import (
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
)
from apps.users.services.user_service import (
    UserService,
    DEPARTMENT_OPTIONS,
    DIVISION_OPTIONS,
    DEPARTMENT_DIVISIONS_MAP,
)
from apps.users.services.department_service import DepartmentService
from apps.users.permissions.role_permissions import (
    IsAdminRole,
    IsAdminOrManager,
    CanAccessOrModifyUser,
)


class UserController(viewsets.ModelViewSet):
    def get_queryset(self):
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