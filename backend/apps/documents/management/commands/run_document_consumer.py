import json
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from confluent_kafka import Consumer, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

from apps.documents.models import Author, Document
from apps.documents.services.kafka_producer import (
    DOCUMENT_TOPIC,
    AUTHOR_TOPIC,
    get_kafka_common_config,
)
from apps.documents.services.es_service import (
    ensure_indexes,
    index_document,
    delete_document_from_es,
    index_author,
    delete_author_from_es,
)


def ensure_topics_exist(topic_names: list[str]):
    admin = AdminClient(get_kafka_common_config())
    meta = admin.list_topics(timeout=5)
    missing = [
        NewTopic(name, num_partitions=1, replication_factor=1)
        for name in topic_names
        if name not in meta.topics
    ]
    if missing:
        futures = admin.create_topics(missing)
        for _, future in futures.items():
            try:
                future.result()
            except Exception:
                pass


class Command(BaseCommand):
    help = "Chạy Kafka Consumer đồng bộ Documents & Authors sang Elasticsearch/OpenSearch"

    def _get_doc_queryset(self):
        return Document.objects.select_related(
            "author", "uploaded_by", "category"
        ).prefetch_related("tags", "shares")

    def handle(self, *args, **options):
        ensure_indexes()
        ensure_topics_exist([DOCUMENT_TOPIC, AUTHOR_TOPIC])

        conf = get_kafka_common_config()
        conf.update({
            "group.id": "hty-es-indexer-group",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "topic.metadata.refresh.interval.ms": 5000,
        })
        consumer = Consumer(conf)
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

                close_old_connections()

                try:
                    data = json.loads(msg.value().decode("utf-8"))
                    event_type = data.get("event_type")

                    if event_type in ("DOCUMENT_CREATED", "DOCUMENT_UPDATED"):
                        doc_id = data.get("document_id")
                        doc = self._get_doc_queryset().filter(id=doc_id).first()
                        if doc:
                            index_document(doc)
                            self.stdout.write(self.style.SUCCESS(f"[{event_type}] Synced Doc {doc_id}"))

                    elif event_type == "DOCUMENT_DELETED":
                        doc_id = data.get("document_id")
                        delete_document_from_es(doc_id)
                        self.stdout.write(self.style.WARNING(f"[{event_type}] Deleted Doc {doc_id}"))

                    elif event_type in ("AUTHOR_CREATED", "AUTHOR_UPDATED"):
                        author_id = data.get("author_id")
                        author = Author.objects.filter(id=author_id).first()
                        if author:
                            index_author(author)
                            if event_type == "AUTHOR_UPDATED":
                                for doc in self._get_doc_queryset().filter(author=author):
                                    index_document(doc)
                            self.stdout.write(self.style.SUCCESS(f"[{event_type}] Synced Author {author_id}"))

                    elif event_type == "AUTHOR_DELETED":
                        author_id = data.get("author_id")
                        delete_author_from_es(author_id)
                        affected_doc_ids = data.get("affected_doc_ids", [])
                        if affected_doc_ids:
                            for doc in self._get_doc_queryset().filter(id__in=affected_doc_ids):
                                index_document(doc)
                        self.stdout.write(self.style.WARNING(f"[{event_type}] Deleted Author {author_id}"))

                    elif event_type in ("CATEGORY_UPDATED", "CATEGORY_DELETED", "TAG_UPDATED", "TAG_DELETED"):
                        affected_doc_ids = data.get("affected_doc_ids", [])
                        if affected_doc_ids:
                            for doc in self._get_doc_queryset().filter(id__in=affected_doc_ids):
                                index_document(doc)
                            self.stdout.write(self.style.SUCCESS(f"[{event_type}] Re-indexed {len(affected_doc_ids)} docs"))

                    consumer.commit(message=msg, asynchronous=False)
                except Exception as e:
                    self.stderr.write(f"Error syncing message: {e}")

        except KeyboardInterrupt:
            self.stdout.write("Stopping Kafka Consumer...")
        finally:
            consumer.close()