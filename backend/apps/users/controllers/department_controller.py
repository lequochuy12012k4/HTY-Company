from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from core.utils import get_client_meta
from apps.users.models import Department, Division, User
from apps.users.permissions.role_permissions import IsAdminRole, CanManageDivision
from apps.users.serializers.department_serializer import DepartmentSerializer, DivisionSerializer
from apps.users.services.department_service import DepartmentService


class DepartmentController(viewsets.ModelViewSet):
    queryset = Department.objects.prefetch_related("divisions").all()
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsAdminRole()]

    def perform_create(self, serializer):
        DepartmentService.create_department(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        DepartmentService.update_department(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_destroy(self, instance):
        DepartmentService.delete_department(instance, self.request.user, meta=get_client_meta(self.request))


class DivisionController(viewsets.ModelViewSet):
    queryset = Division.objects.select_related("department").all()
    serializer_class = DivisionSerializer
    permission_classes = [CanManageDivision]

    def _ensure_manager_own_department(self, department: Department):
        user = self.request.user
        if user.role == User.Role.MANAGER and department.name != user.department:
            raise PermissionDenied("Trưởng phòng chỉ được thao tác Ban trong phòng của mình.")

    def perform_create(self, serializer):
        self._ensure_manager_own_department(serializer.validated_data["department"])
        DepartmentService.create_division(serializer, self.request.user, meta=get_client_meta(self.request))

    def perform_update(self, serializer):
        dept = serializer.validated_data.get("department", serializer.instance.department)
        self._ensure_manager_own_department(dept)
        serializer.save()

    def perform_destroy(self, instance):
        self._ensure_manager_own_department(instance.department)
        DepartmentService.delete_division(instance, self.request.user, meta=get_client_meta(self.request))