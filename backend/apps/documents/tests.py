from datetime import timedelta
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from core.test_utils import FakeRedis, IsolatedMediaMixin, patch_all_redis
from apps.documents.models import Document

User = get_user_model()
VALID_PDF_BYTES = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"


class DocumentSecurityAndWorkflowTests(IsolatedMediaMixin, APITestCase):
    def setUp(self):
        super().setUp()
        self.fake_redis = FakeRedis()
        self.redis_patcher, _ = patch_all_redis(self.fake_redis)
        self.addCleanup(self.redis_patcher.close)

        self.user_a = User.objects.create_user(
            username="user_a",
            email="a@hty.vn",
            password="UserA@2026",
            fullName="Người A",
            department="IT",
            role=User.Role.STAFF,
        )
        self.user_b = User.objects.create_user(
            username="user_b",
            email="b@hty.vn",
            password="UserB@2026",
            fullName="Người B",
            department="HR",
            role=User.Role.STAFF,
        )

    def _pdf_file(self, name="baocao.pdf"):
        return SimpleUploadedFile(name, VALID_PDF_BYTES, content_type="application/pdf")

    @patch("apps.documents.services.document_service.publish_document_event")
    @patch("apps.notifications.services.notification_producer.publish_notification_event")
    def test_upload_magic_bytes_and_idempotency_key(self, mock_notif, mock_doc_kafka):
        self.client.force_authenticate(user=self.user_a)

        # 1. Giả mạo đuôi .pdf từ nội dung file .exe -> bị chặn 400
        fake_pdf = SimpleUploadedFile("virus.pdf", b"MZ\x90\x00fake-exe", content_type="application/pdf")
        bad_res = self.client.post(
            "/api/v1/documents",
            {"title": "File giả", "file": fake_pdf},
            format="multipart",
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("file", bad_res.data)

        # 2. Upload file PDF thật kèm Idempotency-Key -> gọi 2 lần chỉ tạo 1 bản ghi
        idem_headers = {"HTTP_IDEMPOTENCY_KEY": "idem-upload-001"}
        with self.captureOnCommitCallbacks(execute=True):
            res1 = self.client.post(
                "/api/v1/documents",
                {"title": "Báo cáo 2026", "file": self._pdf_file(), "visibility": "PRIVATE"},
                format="multipart",
                **idem_headers,
            )
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        mock_doc_kafka.assert_called_once()
        mock_notif.assert_called_once()

        res2 = self.client.post(
            "/api/v1/documents",
            {"title": "Báo cáo 2026", "file": self._pdf_file(), "visibility": "PRIVATE"},
            format="multipart",
            **idem_headers,
        )
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res1.data["id"], res2.data["id"])
        self.assertEqual(Document.objects.count(), 1)

    @patch("apps.documents.services.document_service.publish_document_event")
    @patch("apps.notifications.services.notification_producer.publish_notification_event")
    def test_sharing_by_email_permissions_and_optimistic_locking(self, _mock_n, _mock_d):
        self.client.force_authenticate(user=self.user_a)
        doc_res = self.client.post(
            "/api/v1/documents",
            {"title": "Tài liệu mật", "file": self._pdf_file(), "visibility": "PRIVATE"},
            format="multipart",
        )
        doc_id = doc_res.data["id"]

        # User B chưa được share -> 404
        self.client.force_authenticate(user=self.user_b)
        self.assertEqual(self.client.get(f"/api/v1/documents/{doc_id}").status_code, status.HTTP_404_NOT_FOUND)

        # User A chia sẻ qua Email với quyền VIEWER
        self.client.force_authenticate(user=self.user_a)
        share_res = self.client.post(
            f"/api/v1/documents/{doc_id}/shares",
            {"shared_with_email": "b@hty.vn", "permission": "VIEWER"},
            format="json",
        )
        self.assertEqual(share_res.status_code, status.HTTP_201_CREATED)

        # User B xem & tải được, nhưng không sửa được (403)
        self.client.force_authenticate(user=self.user_b)
        dl_res = self.client.get(f"/api/v1/documents/{doc_id}/download")
        self.assertEqual(dl_res.status_code, status.HTTP_200_OK)
        b"".join(dl_res.streaming_content)
        if getattr(dl_res, "file_to_stream", None):
            dl_res.file_to_stream.close()

        self.assertEqual(
            self.client.patch(f"/api/v1/documents/{doc_id}", {"title": "Hack"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # User A nâng lên EDITOR (update_or_create cùng email không bị trùng)
        self.client.force_authenticate(user=self.user_a)
        up_share = self.client.post(
            f"/api/v1/documents/{doc_id}/shares",
            {"shared_with_email": "b@hty.vn", "permission": "EDITOR"},
            format="json",
        )
        self.assertEqual(up_share.status_code, status.HTTP_201_CREATED)

        # User B sửa với version=1 -> 200 (version tăng lên 2)
        self.client.force_authenticate(user=self.user_b)
        edit_b = self.client.patch(
            f"/api/v1/documents/{doc_id}",
            {"title": "User B sửa", "version": 1},
            format="json",
        )
        self.assertEqual(edit_b.status_code, status.HTTP_200_OK)
        self.assertEqual(edit_b.data["version"], 2)

        # User A vẫn giữ version=1 cũ bấm lưu -> bị chặn 409 Conflict!
        self.client.force_authenticate(user=self.user_a)
        conflict_a = self.client.patch(
            f"/api/v1/documents/{doc_id}",
            {"title": "User A đè", "version": 1},
            format="json",
        )
        self.assertEqual(conflict_a.status_code, status.HTTP_409_CONFLICT)

    def test_public_share_link_password_and_max_downloads(self):
        self.client.force_authenticate(user=self.user_a)
        doc_res = self.client.post(
            "/api/v1/documents",
            {"title": "Hợp đồng", "file": self._pdf_file(), "visibility": "PRIVATE"},
            format="multipart",
        )
        doc_id = doc_res.data["id"]

        expires = (timezone.now() + timedelta(days=1)).isoformat()
        link_res = self.client.post(
            f"/api/v1/documents/{doc_id}/public-links",
            {"expires_at": expires, "password": "Share@123", "max_downloads": 1},
            format="json",
        )
        self.assertEqual(link_res.status_code, status.HTTP_201_CREATED)
        token = link_res.data["token"]

        # Khách không đăng nhập: sai mật khẩu -> 401
        self.client.force_authenticate(user=None)
        wrong_pw = self.client.post(f"/api/v1/public/share/{token}", {"password": "wrong"}, format="json")
        self.assertEqual(wrong_pw.status_code, status.HTTP_401_UNAUTHORIZED)

        # Đúng mật khẩu -> 200 tải về
        ok_dl = self.client.post(f"/api/v1/public/share/{token}", {"password": "Share@123"}, format="json")
        self.assertEqual(ok_dl.status_code, status.HTTP_200_OK)
        b"".join(ok_dl.streaming_content)
        if getattr(ok_dl, "file_to_stream", None):
            ok_dl.file_to_stream.close()

        # Vượt quá max_downloads=1 -> 403
        over_limit = self.client.post(f"/api/v1/public/share/{token}", {"password": "Share@123"}, format="json")
        self.assertEqual(over_limit.status_code, status.HTTP_403_FORBIDDEN)