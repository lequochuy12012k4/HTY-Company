import json
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from confluent_kafka import Consumer, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

<<<<<<< HEAD
from core.throttling import redis_client
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from apps.documents.models import Document
from apps.documents.services.kafka_producer import get_kafka_common_config
from apps.notifications.models import Notification
from apps.notifications.services.notification_producer import NOTIFICATION_TOPIC
from apps.notifications.services.notification_service import NotificationService

User = get_user_model()


def ensure_topic_exists(topic_name: str):
    admin = AdminClient(get_kafka_common_config())
    meta = admin.list_topics(timeout=5)
    if topic_name not in meta.topics:
        futures = admin.create_topics([NewTopic(topic_name, num_partitions=1, replication_factor=1)])
        for _, future in futures.items():
            try:
                future.result()
            except Exception:
                pass


class Command(BaseCommand):
    help = "Chạy Kafka Consumer xử lý tạo Notification và gửi Email bất đồng bộ"

    def handle(self, *args, **options):
        ensure_topic_exists(NOTIFICATION_TOPIC)

        conf = get_kafka_common_config()
        conf.update({
            "group.id": "hty-notification-group",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "topic.metadata.refresh.interval.ms": 5000,
        })
        consumer = Consumer(conf)
        consumer.subscribe([NOTIFICATION_TOPIC])
        self.stdout.write(self.style.SUCCESS(f"Listening to topic '{NOTIFICATION_TOPIC}'..."))

        try:
            while True:
                msg = consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() != KafkaError._PARTITION_EOF:
                        self.stderr.write(f"Kafka error: {msg.error()}")
                    continue

                close_old_connections()
<<<<<<< HEAD
                dedup_key = None

                try:
                    data = json.loads(msg.value().decode("utf-8"))
                    event_id = data.get("event_id")
                    if event_id:
                        dedup_key = f"hty_company:kafka_done:{event_id}"
                        if not redis_client.set(dedup_key, "1", nx=True, ex=86400):
                            consumer.commit(message=msg, asynchronous=False)
                            continue

=======

                try:
                    data = json.loads(msg.value().decode("utf-8"))
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
                    event_type = data.get("event_type")
                    actor = User.objects.filter(id=data.get("actor_id")).first()
                    doc = Document.objects.filter(id=data.get("document_id")).first()

                    if not doc or not actor:
                        consumer.commit(message=msg, asynchronous=False)
                        continue

                    if event_type == "NOTIFY_DOCUMENT_SHARED":
                        perm = data.get("permission", "VIEWER")
                        title = "Bạn được chia sẻ tài liệu mới"
                        message = f"{actor.fullName} đã chia sẻ tài liệu '{doc.title}' cho bạn với quyền {perm}."

                        if data.get("target_user_id"):
                            recipient = User.objects.filter(id=data["target_user_id"], is_active=True).first()
                            NotificationService.notify_user(
                                recipient, actor, Notification.Type.DOCUMENT_SHARED, title, message, doc
                            )
                        elif data.get("target_department"):
                            users = User.objects.filter(department=data["target_department"], is_active=True)
                            for u in users:
                                NotificationService.notify_user(
                                    u, actor, Notification.Type.DOCUMENT_SHARED, title, message, doc
                                )

                    elif event_type == "NOTIFY_COMMENT_ADDED":
                        preview = data.get("preview", "")
                        if data.get("parent_author_id"):
                            parent_user = User.objects.filter(id=data["parent_author_id"], is_active=True).first()
                            NotificationService.notify_user(
                                parent_user,
                                actor,
                                Notification.Type.COMMENT_REPLY,
                                "Có phản hồi bình luận mới",
                                f"{actor.fullName} đã trả lời bình luận của bạn ở '{doc.title}': {preview}",
                                doc,
                            )
                        NotificationService.notify_user(
                            doc.uploaded_by,
                            actor,
                            Notification.Type.COMMENT_ADDED,
                            "Tài liệu có bình luận mới",
                            f"{actor.fullName} đã bình luận trên tài liệu '{doc.title}': {preview}",
                            doc,
                        )

                    elif event_type == "NOTIFY_DOCUMENT_NEW":
                        if doc.visibility == Document.Visibility.DEPARTMENT and actor.department:
                            peers = User.objects.filter(department=actor.department, is_active=True)
                            for u in peers:
                                NotificationService.notify_user(
                                    u,
                                    actor,
                                    Notification.Type.DOCUMENT_NEW,
                                    "Tài liệu mới trong phòng",
                                    f"{actor.fullName} vừa tải lên tài liệu '{doc.title}'.",
                                    doc,
                                )

                    consumer.commit(message=msg, asynchronous=False)
                except Exception as e:
<<<<<<< HEAD
                    if dedup_key:
                        redis_client.delete(dedup_key)
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
                    self.stderr.write(f"Notification consumer error: {e}")

        except KeyboardInterrupt:
            self.stdout.write("Stopping Notification Consumer...")
        finally:
            consumer.close()