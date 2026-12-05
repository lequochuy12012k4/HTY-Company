<<<<<<< HEAD
import uuid
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from apps.documents.services.kafka_producer import _publish

NOTIFICATION_TOPIC = "notification_events"


def publish_notification_event(event_type: str, data: dict):
<<<<<<< HEAD
    payload = {"event_id": str(uuid.uuid4()), "event_type": event_type, **data}
=======
    payload = {"event_type": event_type, **data}
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    _publish(NOTIFICATION_TOPIC, event_type, payload)