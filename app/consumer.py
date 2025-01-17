import json
import os
import sys

import pinject
from kafka import KafkaConsumer
from kafka.errors import KafkaError
from loguru import logger as loguru_logger

# Add "app" root to PYTHONPATH so we can import from app i.e. from app import create_app.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402
from app.constants import SMS_BATCH_TOPIC  # noqa: E402
from app.core.exceptions import AppExceptionCase  # noqa: E402
from config import settings  # noqa: E402

MESSAGE_ID = SMS_BATCH_TOPIC.format(settings.kafka_subscription).upper()

if __name__ == "__main__":
    loguru_logger.info("CONNECTING TO KAFKA SERVER")
    try:
        consumer = KafkaConsumer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split("|"),
            auto_offset_reset="earliest",
            group_id=MESSAGE_ID,
            security_protocol=settings.kafka_security_protocol,
            sasl_mechanism=settings.kafka_sasl_mechanism,
            sasl_plain_username=settings.kafka_server_username,
            sasl_plain_password=settings.kafka_server_password,
            enable_auto_commit=False,
        )
    except KafkaError as exc:
        loguru_logger.error(f"KafkaError({exc}) occurred while connecting")
    else:
        subscription = MESSAGE_ID.split("|")
        consumer.subscribe(subscription)
        loguru_logger.info(f"Topic Subscription List: {subscription}")
        loguru_logger.info("AWAITING MESSAGES\n")

        app = create_app()
        # Create Application before importing from app
        from app.controllers.v1 import SegregationController

        for msg in consumer:
            message = json.loads(msg.value)
            data, metadata = message.get("data"), message.get("metadata")
            batch_id = data.get("batch_id")
            total = len(data.get("recipients"))
            loguru_logger.info(
                f"SmsBatch[{settings.app_name}({settings.app_env}) | Batch{batch_id, total} | received]"  # noqa
            )
            obj_graph = pinject.new_object_graph(
                modules=None,
                classes=[SegregationController],
            )
            route_controller: SegregationController = obj_graph.provide(
                SegregationController
            )
            try:
                route_controller.sms_batch(obj_data=data, metadata=metadata)
                loguru_logger.info(
                    f"SmsBatch[{settings.app_name}({settings.app_env}) | Batch{batch_id, total} | successful]\n"  # noqa
                )
            except AppExceptionCase:
                loguru_logger.info(
                    f"SmsBatch[{settings.app_name}({settings.app_env}) | Batch{batch_id, total} | failed]"  # noqa
                )
            consumer.commit()
            loguru_logger.info(
                f"SmsBatch[{settings.app_name}({settings.app_env}) | Batch{batch_id, total} | offset commit successful]"  # noqa
            )
