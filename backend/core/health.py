import logging
from confluent_kafka.admin import AdminClient
from django.db import connection
from django.http import JsonResponse

from core.throttling import redis_client
from apps.documents.services.es_service import get_search_client
from apps.documents.services.kafka_producer import get_kafka_common_config

logger = logging.getLogger(__name__)


def health_live(request):
    return JsonResponse({"status": "ok"})


def health_ready(request):
    checks = {}
    all_ok = True

    # 1. PostgreSQL
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        checks["postgres"] = "ok"
    except Exception as e:
        logger.error(f"Healthcheck PostgreSQL failed: {e}")
        checks["postgres"] = "unavailable"
        all_ok = False

    # 2. Redis / Valkey
    try:
        redis_client.ping()
        checks["redis"] = "ok"
    except Exception as e:
        logger.error(f"Healthcheck Redis failed: {e}")
        checks["redis"] = "unavailable"
        all_ok = False

    # 3. Elasticsearch / OpenSearch
    try:
        ok = get_search_client().ping()
        checks["search"] = "ok" if ok else "unavailable"
        if not ok:
            all_ok = False
    except Exception as e:
        logger.error(f"Healthcheck Search failed: {e}")
        checks["search"] = "unavailable"
        all_ok = False

    # 4. Apache Kafka
    try:
        admin = AdminClient(get_kafka_common_config())
        meta = admin.list_topics(timeout=3)
        ok = len(meta.brokers) > 0
        checks["kafka"] = "ok" if ok else "unavailable"
        if not ok:
            all_ok = False
    except Exception as e:
        logger.error(f"Healthcheck Kafka failed: {e}")
        checks["kafka"] = "unavailable"
        all_ok = False

    return JsonResponse(
        {"status": "ok" if all_ok else "degraded", "checks": checks},
        status=200 if all_ok else 503,
    )