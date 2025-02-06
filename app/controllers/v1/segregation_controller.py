from typing import List

from fastapi.logger import logger
from quantum_notify_auth.constants import SMS_SEGREGATION_SIZE
from quantum_notify_auth.exceptions import AppException
from quantum_notify_auth.utils import (
    list_of_dict_to_set,
    load_in_batches,
    set_to_list_of_dict,
)

from app.models import NetworkPrefixModel
from app.producer import KafkaPublisher


class SegregationController:
    def sms_batch(self, obj_data: dict, metadata: dict):
        recipients = obj_data.get("recipients")
        network_prefixes = NetworkPrefixModel.get_recipient_prefix()
        for batch in load_in_batches(data=recipients, size=SMS_SEGREGATION_SIZE):
            batch = self.format_recipients(batch)
            if obj_data.get("priority") == "high_priority":
                self.create_sms_network_queue(
                    obj_data=obj_data,
                    metadata=metadata,
                    batch=batch,
                    network_prefixes=network_prefixes,
                )
            else:
                self.create_segregated_batch(
                    obj_data=obj_data,
                    metadata=metadata,
                    recipients=batch,
                    queue=obj_data.get("priority"),
                )
        return None

    def create_sms_network_queue(
        self, obj_data: dict, metadata: dict, batch: list, network_prefixes: List[tuple]
    ):
        for network in network_prefixes:
            name, prefix = network
            network_recipients, other_recipients = self.filter_recipients(
                recipients=batch, prefix=prefix
            )
            if network_recipients:
                self.create_segregated_batch(
                    obj_data=obj_data,
                    metadata=metadata,
                    recipients=network_recipients,
                    queue=f"{obj_data.get('priority')}_{name}",
                )
            batch = other_recipients
        if batch:
            self.create_segregated_batch(
                obj_data=obj_data,
                metadata=metadata,
                recipients=batch,
                queue=f"{obj_data.get('priority')}_mtn",
            )
        return None

    # noinspection PyMethodMayBeStatic
    def create_segregated_batch(
        self, obj_data: dict, metadata: dict, recipients: list, queue: str
    ):
        from app.tasks import publish_to_rabbitmq

        queue = queue.lower()
        message = {
            "data": {
                "user_id": obj_data.get("user_id"),
                "sms_id": obj_data.get("sms_id"),
                "batch_id": obj_data.get("batch_id"),
                "sender": obj_data.get("sender"),
                "recipients": recipients,
                "message": obj_data.get("message"),
                "priority": obj_data.get("priority"),
                "webhook_url": obj_data.get("webhook_url"),
            },
            "metadata": {
                "topic": metadata.get("topic"),
                "retry": metadata.get("retry"),
                "queue": queue,
            },
        }
        try:
            publish_to_rabbitmq(queue=queue, message=message)
        except AppException.InternalServerException:
            logger.error(
                f"SegregationPublishError{obj_data.get('sms_id'), obj_data.get('batch_id')}"  # noqa
            )
            KafkaPublisher.publish_to_kafka(topic=metadata.get("topic"), value=message)
        return None

    # noinspection PyMethodMayBeStatic
    def format_recipients(self, recipients: list):
        if any(isinstance(recipient, str) for recipient in recipients):
            recipients = [{"number": recipient} for recipient in recipients]
        return recipients

    # noinspection PyMethodMayBeStatic
    def filter_recipients(self, recipients: list, prefix: list):
        numbers = []
        for recipient in recipients:
            number = recipient.get("number")
            if f"0{number[4:6]}" in prefix:
                numbers.append(recipient)
        difference = list_of_dict_to_set(recipients) - list_of_dict_to_set(numbers)
        return numbers, set_to_list_of_dict(difference)
