import json
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from confluent_kafka import Consumer, KafkaError

from apps.documents.models import Author, Document
from apps.documents.services.kafka_producer import DOCUMENT_TOPIC, AUTHOR_TOPIC
from apps.documents.services.es_service import (
    ensure_indexes,
    index_document,
    delete_document_from_es,
    index_author,
    delete_author_from_es,
)


class Command(BaseCommand):
    help = "Chạy Kafka Consumer đồng bộ Documents & Authors sang Elasticsearch"

    def _get_doc_queryset(self):
        return Document.objects.select_related(
            "author", "uploaded_by", "category"
        ).prefetch_related("tags", "shares")

    def handle(self, *args, **options):
        ensure_indexes()
        consumer = Consumer({
            "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
            "group.id": "hty-es-indexer-group",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,  # Chỉ commit sau khi ES xử lý xong
        })
        consumer.subscribe([DOCUMENT_TOPIC, AUTHOR_TOPIC])
        self.stdout.write(
            self.style.SUCCESS(f"Listening to topics: '{DOCUMENT_TOPIC}', '{AUTHOR_TOPIC}'...")
        )

        try:
            while True:
                msg = consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() != KafkaError._PARTITION_EOF:
                        self.stderr.write(f"Kafka error: {msg.error()}")
                    continue

                # Đảm bảo kết nối PostgreSQL luôn tươi mới khi worker chạy dài hạn
                close_old_connections()

                try:
                    data = json.loads(msg.value().decode("utf-8"))
                    event_type = data.get("event_type")

                    # 1. Sự kiện Document (bao gồm cả lúc thay đổi DocumentShare)
                    if event_type in ("DOCUMENT_CREATED", "DOCUMENT_UPDATED"):
                        doc_id = data.get("document_id")
                        doc = self._get_doc_queryset().filter(id=doc_id).first()
                        if doc:
                            index_document(doc)
                            self.stdout.write(
                                self.style.SUCCESS(f"[{event_type}] Synced Doc {doc_id} -> ES")
                            )
                        else:
                            self.stderr.write(f"[{event_type}] Document {doc_id} not found in DB")

                    elif event_type == "DOCUMENT_DELETED":
                        doc_id = data.get("document_id")
                        delete_document_from_es(doc_id)
                        self.stdout.write(
                            self.style.WARNING(f"[{event_type}] Deleted Doc {doc_id} from ES")
                        )

                    # 2. Sự kiện Author
                    elif event_type in ("AUTHOR_CREATED", "AUTHOR_UPDATED"):
                        author_id = data.get("author_id")
                        author = Author.objects.filter(id=author_id).first()
                        if author:
                            index_author(author)
                            if event_type == "AUTHOR_UPDATED":
                                docs = self._get_doc_queryset().filter(author=author)
                                for doc in docs:
                                    index_document(doc)
                            self.stdout.write(
                                self.style.SUCCESS(f"[{event_type}] Synced Author {author_id} -> ES")
                            )
                        else:
                            self.stderr.write(f"[{event_type}] Author {author_id} not found in DB")

                    elif event_type == "AUTHOR_DELETED":
                        author_id = data.get("author_id")
                        delete_author_from_es(author_id)
                        affected_doc_ids = data.get("affected_doc_ids", [])
                        if affected_doc_ids:
                            docs = self._get_doc_queryset().filter(id__in=affected_doc_ids)
                            for doc in docs:
                                index_document(doc)
                        self.stdout.write(
                            self.style.WARNING(f"[{event_type}] Deleted Author {author_id} from ES")
                        )

                    # 3. Sự kiện Category / Tag thay đổi hoặc bị xóa
                    elif event_type in ("CATEGORY_UPDATED", "CATEGORY_DELETED", "TAG_UPDATED", "TAG_DELETED"):
                        affected_doc_ids = data.get("affected_doc_ids", [])
                        if affected_doc_ids:
                            docs = self._get_doc_queryset().filter(id__in=affected_doc_ids)
                            count = 0
                            for doc in docs:
                                index_document(doc)
                                count += 1
                            self.stdout.write(
                                self.style.SUCCESS(f"[{event_type}] Re-indexed {count} docs -> ES")
                            )

                    # Xác nhận đã đồng bộ thành công với Kafka
                    consumer.commit(message=msg, asynchronous=False)

                except Exception as e:
                    self.stderr.write(f"Error syncing message to ES: {e}")

        except KeyboardInterrupt:
            self.stdout.write("Stopping Kafka Consumer...")
        finally:
            consumer.close()