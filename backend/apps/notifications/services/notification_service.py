import logging
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
<<<<<<< HEAD

from core.cache import CacheService
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from apps.documents.models import Document
from apps.notifications.models import Notification, NotificationPreference

logger = logging.getLogger(__name__)
User = get_user_model()


class NotificationService:
    @staticmethod
    def get_or_create_preference(user) -> NotificationPreference:
        pref, _ = NotificationPreference.objects.get_or_create(user=user)
        return pref

    @staticmethod
    def _send_email_safe(to_email: str, subject: str, body: str):
        if not to_email:
            return
        try:
            send_mail(
                subject=f"[HTY-Company] {subject}",
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                fail_silently=False,
            )
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")

    @staticmethod
    def notify_user(recipient, actor, ntype: str, title: str, message: str, doc: Document = None):
        if not recipient or (actor and recipient.id == actor.id):
            return
        pref = NotificationService.get_or_create_preference(recipient)

        in_app_enabled = (
            (ntype == Notification.Type.DOCUMENT_NEW and pref.in_app_new_document)
            or (ntype == Notification.Type.DOCUMENT_SHARED and pref.in_app_shared)
            or (ntype in (Notification.Type.COMMENT_ADDED, Notification.Type.COMMENT_REPLY) and pref.in_app_comment)
            or ntype == Notification.Type.SYSTEM
        )
        if in_app_enabled:
            Notification.objects.create(
                recipient=recipient,
                actor=actor,
                type=ntype,
                title=title,
                message=message,
                document=doc,
            )
<<<<<<< HEAD
            CacheService.delete(f"unread:{recipient.id}")
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

        email_enabled = (
            (ntype == Notification.Type.DOCUMENT_SHARED and pref.email_shared)
            or (ntype in (Notification.Type.COMMENT_ADDED, Notification.Type.COMMENT_REPLY) and pref.email_comment)
        )
        if email_enabled:
            NotificationService._send_email_safe(recipient.email, title, message)