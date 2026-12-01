import uuid
from django.db import models


class Department(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Tên phòng", max_length=100, unique=True)
    description = models.TextField("Mô tả", blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "departments"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Division(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name="divisions"
    )
    name = models.CharField("Tên ban", max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "divisions"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["department", "name"],
                name="unique_division_name_per_department",
            )
        ]

    def __str__(self):
        return f"{self.department.name} - {self.name}"