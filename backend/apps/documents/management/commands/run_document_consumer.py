import json
from django.core.management.base import BaseCommand
from django.conf import settings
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

    def handle(self, *args, **options):
        ensure_indexes()
        consumer = Consumer({
            "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
            "group.id": "hty-es-indexer-group",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,  # Chỉ commit khi ES đã xử lý xong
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

                try:
                    data = json.loads(msg.value().decode("utf-8"))
                    event_type = data.get("event_type")

                    if event_type in ("DOCUMENT_CREATED", "DOCUMENT_UPDATED"):
                        doc_id = data.get("document_id")
                        doc = Document.objects.select_related("author", "uploaded_by").filter(id=doc_id).first()
                        if doc:
                            index_document(doc)
                            self.stdout.write(self.style.SUCCESS(f"[{event_type}] Synced Doc {doc_id} -> ES"))

                    elif event_type == "DOCUMENT_DELETED":
                        doc_id = data.get("document_id")
                        delete_document_from_es(doc_id)
                        self.stdout.write(self.style.WARNING(f"[{event_type}] Deleted Doc {doc_id} from ES"))

                    elif event_type in ("AUTHOR_CREATED", "AUTHOR_UPDATED"):
                        author_id = data.get("author_id")
                        author = Author.objects.filter(id=author_id).first()
                        if author:
                            index_author(author)
                            if event_type == "AUTHOR_UPDATED":
                                for doc in Document.objects.filter(author=author).select_related("author", "uploaded_by"):
                                    index_document(doc)
                            self.stdout.write(self.style.SUCCESS(f"[{event_type}] Synced Author {author_id} -> ES"))

                    elif event_type == "AUTHOR_DELETED":
                        author_id = data.get("author_id")
                        delete_author_from_es(author_id)
                        affected_doc_ids = data.get("affected_doc_ids", [])
                        if affected_doc_ids:
                            for doc in Document.objects.filter(id__in=affected_doc_ids).select_related("author", "uploaded_by"):
                                index_document(doc)
                        self.stdout.write(self.style.WARNING(f"[{event_type}] Deleted Author {author_id} from ES"))

                    # Xác nhận đã đồng bộ thành công với Kafka
                    consumer.commit(message=msg, asynchronous=False)

                except Exception as e:
                    self.stderr.write(f"Error syncing message to ES: {e}")

        except KeyboardInterrupt:
            self.stdout.write("Stopping Kafka Consumer...")
        finally:
            consumer.close()