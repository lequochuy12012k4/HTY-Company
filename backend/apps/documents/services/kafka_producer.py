import json
import logging
from confluent_kafka import Producer
from django.conf import settings

logger = logging.getLogger(__name__)
DOCUMENT_TOPIC = "document_events"
AUTHOR_TOPIC = "author_events"
_producer = None


def get_kafka_producer() -> Producer:
    global _producer
    if _producer is None:
        _producer = Producer({
            "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
            "client.id": "hty-django-producer",
        })
    return _producer

def _delivery_report(err, msg):
    if err is not None:
        logger.error(f"Kafka delivery failed: {err}")


def _publish(topic: str, key: str, payload: dict):
    try:
        producer = get_kafka_producer()
        producer.produce(
            topic=topic,
            key=key,
            value=json.dumps(payload).encode("utf-8"),
            callback=_delivery_report,
        )
        producer.flush(timeout=2.0)
    except Exception as e:
        logger.error(f"Failed to publish Kafka event to {topic}: {e}")


def publish_document_event(event_type: str, document_id):
    doc_id_str = str(document_id)
    _publish(
        DOCUMENT_TOPIC,
        doc_id_str,
        {"event_type": event_type, "document_id": doc_id_str},
    )


def publish_author_event(event_type: str, author_id, affected_doc_ids=None):
    author_id_str = str(author_id)
    payload = {
        "event_type": event_type,
        "author_id": author_id_str,
        "affected_doc_ids": [str(d) for d in (affected_doc_ids or [])],
    }
    _publish(AUTHOR_TOPIC, author_id_str, payload)

def publish_metadata_reindex_event(event_type: str, affected_doc_ids: list):
    if not affected_doc_ids:
        return
    payload = {
        "event_type": event_type,
        "affected_doc_ids": [str(d) for d in affected_doc_ids],
    }
    _publish(DOCUMENT_TOPIC, event_type, payload)