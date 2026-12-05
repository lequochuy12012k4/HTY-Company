import uuid
from apps.documents.services.kafka_producer import _publish

NOTIFICATION_TOPIC = "notification_events"


def publish_notification_event(event_type: str, data: dict):
    payload = {"event_id": str(uuid.uuid4()), "event_type": event_type, **data}
    _publish(NOTIFICATION_TOPIC, event_type, payload)