from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from core.test_utils import FakeRedis, patch_all_redis
from apps.users.models import Department, Division
from apps.users.services.redis_token_service import RedisTokenService

User = get_user_model()


@override_settings(TURNSTILE_SECRET_KEY="")
class UserAuthAndRBACTests(APITestCase):
    def setUp(self):
        super().setUp()
        self.fake_redis = FakeRedis()
        self.redis_patcher, _ = patch_all_redis(self.fake_redis)
        self.addCleanup(self.redis_patcher.close)

        self.dept_it = Department.objects.create(name="IT")
        self.div_sw = Division.objects.create(department=self.dept_it, name="Phần mềm")
        self.dept_hr = Department.objects.create(name="Phòng Nhân sự")
        self.div_hr = Division.objects.create(department=self.dept_hr, name="Tuyển dụng")

        self.admin = User.objects.create_superuser(
            username="admin_test", email="admin@hty.vn", password="Admin@2026", fullName="Admin"
        )
        self.manager_it = User.objects.create_user(
            username="manager_it",
            email="mgr_it@hty.vn",
            password="Manager@2026",
            fullName="Trưởng phòng IT",
            department="IT",
            division="Phần mềm",
            role=User.Role.MANAGER,
        )
        self.staff_it = User.objects.create_user(
            username="staff_it",
            email="staff_it@hty.vn",
            password="Staff@2026",
            fullName="Nhân viên IT",
            department="IT",
            division="Phần mềm",
            role=User.Role.STAFF,
        )
        self.staff_hr = User.objects.create_user(
            username="staff_hr",
            email="staff_hr@hty.vn",
            password="Staff@2026",
            fullName="Nhân viên HR",
            department="Phòng Nhân sự",
            division="Tuyển dụng",
            role=User.Role.STAFF,
        )

    def test_register_validation_and_forced_staff_role(self):
        # 1. Mật khẩu trùng username hoặc thiếu ký hiệu -> bị chặn 400
        bad_res = self.client.post(
            "/api/v1/auth/register",
            {
                "username": "nguyenvana",
                "fullName": "Nguyễn Văn A",
                "email": "nva@hty.vn",
                "department": "IT",
                "division": "Phần mềm",
                "password": "nguyenvana",
            },
            format="json",
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", bad_res.data)

        # 2. Chọn Ban không thuộc Phòng -> bị chặn 400
        mismatch_res = self.client.post(
            "/api/v1/auth/register",
            {
                "username": "nguyenvana",
                "fullName": "Nguyễn Văn A",
                "email": "nva@hty.vn",
                "department": "IT",
                "division": "Tuyển dụng",
                "password": "Strong@2026",
            },
            format="json",
        )
        self.assertEqual(mismatch_res.status_code, status.HTTP_400_BAD_REQUEST)

        # 3. Đăng ký hợp lệ (kể cả cố tình truyền role=ADMIN vẫn bị ép về STAFF)
        ok_res = self.client.post(
            "/api/v1/auth/register",
            {
                "username": "nguyenvana",
                "fullName": "Nguyễn Văn A",
                "email": "nva@hty.vn",
                "department": "IT",
                "division": "Phần mềm",
                "password": "Strong@2026",
                "role": "ADMIN",
            },
            format="json",
        )
        self.assertEqual(ok_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ok_res.data["user"]["role"], User.Role.STAFF)

    def test_login_cookie_redis_hash_rotation_and_logout_blacklist(self):
        with self.captureOnCommitCallbacks(execute=True):
            login_res = self.client.post(
                "/api/v1/auth/login",
                {"username": "staff_it", "password": "Staff@2026"},
                format="json",
            )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        access_1 = login_res.data["accessToken"]
        self.assertIn("refreshToken", login_res.cookies)
        raw_refresh_1 = login_res.cookies["refreshToken"].value

        # Kiểm tra Redis lưu bản hash SHA-256
        redis_keys = list(self.fake_redis.scan_iter(f"{RedisTokenService.REFRESH_PREFIX}:*"))
        self.assertEqual(len(redis_keys), 1)
        stored_val = self.fake_redis.get(redis_keys[0])
        self.assertEqual(stored_val, RedisTokenService.hash_token(raw_refresh_1))

        # Refresh token rotation (truyền cookie và cả body dự phòng)
        self.client.cookies["refreshToken"] = raw_refresh_1
        ref_res = self.client.post(
            "/api/v1/auth/refresh_token",
            {"refreshToken": raw_refresh_1},
            format="json",
        )
        self.assertEqual(ref_res.status_code, status.HTTP_200_OK)
        access_2 = ref_res.data["accessToken"]
        raw_refresh_2 = ref_res.cookies.get("refreshToken", {}).value if "refreshToken" in ref_res.cookies else raw_refresh_1

        # Dùng lại refresh_1 đã bị thu hồi -> phải báo 401
        self.client.cookies["refreshToken"] = raw_refresh_1
        reuse_res = self.client.post(
            "/api/v1/auth/refresh_token",
            {"refreshToken": raw_refresh_1},
            format="json",
        )
        self.assertEqual(reuse_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # Logout với access_2 và refresh_2
        self.client.cookies["refreshToken"] = raw_refresh_2
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_2}")
        with self.captureOnCommitCallbacks(execute=True):
            out_res = self.client.post(
                "/api/v1/auth/logout",
                {"refreshToken": raw_refresh_2},
                format="json",
            )
        self.assertEqual(out_res.status_code, status.HTTP_200_OK, getattr(out_res, "data", None))

        # Gọi /api/v1/auth/me bằng access_2 đã logout -> 401
        me_res = self.client.get("/api/v1/auth/me")
        self.assertEqual(me_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_rate_limit_429(self):
        for _ in range(5):
            r = self.client.post(
                "/api/v1/auth/login",
                {"username": "staff_it", "password": "Wrong@2026"},
                format="json",
            )
            self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

        blocked = self.client.post(
            "/api/v1/auth/login",
            {"username": "staff_it", "password": "Wrong@2026"},
            format="json",
        )
        self.assertEqual(blocked.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        self.assertIn("retry_after", blocked.data)

    def test_rbac_manager_and_staff_permissions(self):
        # STAFF không xem được danh sách user
        self.client.force_authenticate(user=self.staff_it)
        self.assertEqual(self.client.get("/api/v1/users").status_code, status.HTTP_403_FORBIDDEN)

        # MANAGER chỉ thấy user thuộc phòng IT và chỉ sửa được STAFF phòng IT
        self.client.force_authenticate(user=self.manager_it)
        list_res = self.client.get("/api/v1/users")
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        returned_usernames = {u["username"] for u in list_res.data["results"]}
        self.assertIn("staff_it", returned_usernames)
        self.assertNotIn("staff_hr", returned_usernames)

        # MANAGER sửa STAFF cùng phòng (không đổi được role sang ADMIN)
        patch_staff = self.client.patch(
            f"/api/v1/users/{self.staff_it.id}",
            {"fullName": "NV IT Mới", "role": "ADMIN"},
            format="json",
        )
        self.assertEqual(patch_staff.status_code, status.HTTP_200_OK)
        self.staff_it.refresh_from_db()
        self.assertEqual(self.staff_it.fullName, "NV IT Mới")
        self.assertEqual(self.staff_it.role, User.Role.STAFF)

        # MANAGER thêm Ban trong phòng mình -> OK; thêm vào phòng khác -> 403
        own_div = self.client.post(
            "/api/v1/divisions", {"department": str(self.dept_it.id), "name": "DevOps"}, format="json"
        )
        self.assertEqual(own_div.status_code, status.HTTP_201_CREATED)

        other_div = self.client.post(
            "/api/v1/divisions", {"department": str(self.dept_hr.id), "name": "Lậu"}, format="json"
        )
        self.assertEqual(other_div.status_code, status.HTTP_403_FORBIDDEN)