import json
import logging
import os
<<<<<<< HEAD
import tempfile
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from confluent_kafka import Producer
from django.conf import settings

logger = logging.getLogger(__name__)
DOCUMENT_TOPIC = "document_events"
AUTHOR_TOPIC = "author_events"
_producer = None
<<<<<<< HEAD
_ca_written = False


def get_kafka_common_config() -> dict:
    """Tự động trả về config Local (PLAINTEXT) hoặc Aiven Cloud (SASL_SSL) trên cả Windows & Linux"""
    global _ca_written
=======


def get_kafka_common_config() -> dict:
    """Tự động trả về config Local (PLAINTEXT) hoặc Aiven Cloud (SASL_SSL)"""
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    conf = {"bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS}

    username = os.getenv("KAFKA_SASL_USERNAME", "").strip()
    password = os.getenv("KAFKA_SASL_PASSWORD", "").strip()
    ca_pem = os.getenv("KAFKA_CA_CERT", "").strip()

    if username and password:
        conf.update({
            "security.protocol": "SASL_SSL",
            "sasl.mechanisms": "SCRAM-SHA-256",
            "sasl.username": username,
            "sasl.password": password,
        })
<<<<<<< HEAD

        normalized_pem = ca_pem.replace("\\n", "\n").replace("\r\n", "\n").strip()
        local_ca = os.path.join(str(settings.BASE_DIR), "ca.pem")

        if "BEGIN CERTIFICATE" in normalized_pem and "END CERTIFICATE" in normalized_pem:
            ca_path = os.path.join(tempfile.gettempdir(), "aiven_kafka_ca.pem")
            if not _ca_written or not os.path.exists(ca_path):
                with open(ca_path, "w", encoding="utf-8") as f:
                    f.write(normalized_pem + "\n")
                _ca_written = True
            conf["ssl.ca.location"] = ca_path
        elif ca_pem and os.path.exists(
            ca_pem if os.path.isabs(ca_pem) else os.path.join(str(settings.BASE_DIR), ca_pem)
        ):
            conf["ssl.ca.location"] = (
                ca_pem if os.path.isabs(ca_pem) else os.path.join(str(settings.BASE_DIR), ca_pem)
            )
        elif os.path.exists(local_ca):
            conf["ssl.ca.location"] = local_ca
=======
        if ca_pem:
            ca_path = "/tmp/aiven_kafka_ca.pem"
            if not os.path.exists(ca_path):
                with open(ca_path, "w", encoding="utf-8") as f:
                    f.write(ca_pem.replace("\\n", "\n"))
            conf["ssl.ca.location"] = ca_path
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    return conf


def get_kafka_producer() -> Producer:
    global _producer
    if _producer is None:
        conf = get_kafka_common_config()
        conf["client.id"] = "hty-django-producer"
        _producer = Producer(conf)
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
        producer.flush(timeout=3.0)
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
    _publish(
        AUTHOR_TOPIC,
        author_id_str,
        {
            "event_type": event_type,
            "author_id": author_id_str,
            "affected_doc_ids": [str(d) for d in (affected_doc_ids or [])],
        },
    )


def publish_metadata_reindex_event(event_type: str, affected_doc_ids: list):
    if not affected_doc_ids:
        return
    _publish(
        DOCUMENT_TOPIC,
        event_type,
        {"event_type": event_type, "affected_doc_ids": [str(d) for d in affected_doc_ids]},
    )