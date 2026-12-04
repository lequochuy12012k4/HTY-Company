from rest_framework import serializers
from apps.users.models import Department, Division


class DivisionSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Division
        fields = ("id", "department", "department_name", "name", "created_at")
        read_only_fields = ("id", "created_at")


class DepartmentSerializer(serializers.ModelSerializer):
    divisions = DivisionSerializer(many=True, read_only=True)

    class Meta:
        model = Department
        fields = ("id", "name", "description", "divisions", "created_at")
        read_only_fields = ("id", "created_at")