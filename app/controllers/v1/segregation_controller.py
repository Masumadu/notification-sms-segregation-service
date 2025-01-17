from typing import List

from app.constants import SMS_DISPATCH_SIZE
from app.core.exceptions import AppException
from app.models import NetworkPrefixModel
from app.producer import KafkaPublisher
from app.utils import list_of_dict_to_set, load_in_batches, set_to_list_of_dict


class SegregationController:
    def sms_batch(self, obj_data: dict):
        recipients = obj_data.get("recipients")
        network_prefixes = NetworkPrefixModel.get_recipient_prefix()
        for batch in load_in_batches(data=recipients, size=SMS_DISPATCH_SIZE):
            self.create_sms_network_queue(obj_data, batch, network_prefixes)
        return None

    def create_sms_network_queue(
        self, obj_data: dict, batch: list, network_prefixes: List[tuple]
    ):
        batch = self.format_recipients(batch)
        for network in network_prefixes:
            name, prefix = network
            network_recipients, other_recipients = self.filter_recipients(
                recipients=batch, prefix=prefix
            )
            if network_recipients:
                self.create_segregated_batch(
                    queue=f"{obj_data.get('queue')}_{name}",
                    obj_data=obj_data,
                    recipients=network_recipients,
                )
            batch = other_recipients
        if batch:
            self.create_segregated_batch(
                queue=f"{obj_data.get('queue')}_mtn",
                obj_data=obj_data,
                recipients=batch,
            )
        return None

    # noinspection PyMethodMayBeStatic
    def create_segregated_batch(self, queue: str, obj_data: dict, recipients: list):
        from app.tasks import publish_to_rabbitmq

        try:
            publish_to_rabbitmq(
                queue=queue,
                sms_data={
                    "sms_id": obj_data.get("sms_id"),
                    "sender": obj_data.get("sender"),
                    "recipients": recipients,
                    "message": obj_data.get("message"),
                    "type": obj_data.get("type"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "user_id": obj_data.get("user_id"),
                    "batch_id": obj_data.get("batch_id"),
                    "queue": queue,
                },
            )
        except AppException.InternalServerException:
            KafkaPublisher.publish_to_kafka(
                topic=obj_data.get("topic"),
                value={
                    "sms_id": obj_data.get("sms_id"),
                    "sender": obj_data.get("sender"),
                    "recipients": recipients,
                    "message": obj_data.get("message"),
                    "type": obj_data.get("type"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "user_id": obj_data.get("user_id"),
                    "batch_id": obj_data.get("batch_id"),
                    "topic": obj_data.get("topic"),
                    "queue": obj_data.get("queue"),
                },
            )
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
