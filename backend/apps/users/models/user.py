from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
import uuid

class CustomUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", User.Role.ADMIN)
        extra_fields.setdefault("fullName", username)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        STAFF = "STAFF", "Nhân viên"
        MANAGER = "MANAGER", "Trưởng phòng"
        ADMIN = "ADMIN", "Admin"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fullName = models.CharField("Full Name", max_length=150)
    email = models.EmailField("Email", unique=True)
<<<<<<< HEAD
    department = models.CharField("Department", max_length=100, blank=True, default="",db_index=True)
    division = models.CharField("Division", max_length=100, blank=True, default="")
    role = models.CharField(
        "Vai trò",
        max_length=20,
        choices=Role.choices,
        default=Role.STAFF,
        db_index=True,
    )
=======
    department = models.CharField("Department", max_length=100, blank=True, default="")
    division = models.CharField("Division", max_length=100, blank=True, default="")
    role = models.CharField(
        "Role",
        max_length=20,
        choices=Role.choices,
        default=Role.STAFF,
    )

>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    objects = CustomUserManager()

    REQUIRED_FIELDS = ["email", "fullName"]

    class Meta:
        db_table = "users"
        ordering = ["-date_joined"]
<<<<<<< HEAD
        indexes = [
            models.Index(fields=["role", "department"], name="idx_user_role_dept"),
        ]
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    def __str__(self):
        return f"{self.fullName} ({self.username}) - {self.get_role_display()}"