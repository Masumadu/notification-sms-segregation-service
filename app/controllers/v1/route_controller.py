from app.constants import SMS_DISPATCH_BATCH_SIZE
from app.core.exceptions import AppException
from app.producer import publish_to_kafka
from app.services import RedisService
from app.utils import (
    http_request_with_exc_handler,
    list_of_dict_to_set,
    load_in_batches,
    set_to_list_of_dict,
)
from config import settings


class RouteController:
    def __init__(self, redis_service: RedisService):
        self.redis_service = redis_service

    # noinspection PyMethodMayBeStatic
    def get_routes(self, message_type: str, user_id: str):
        response = http_request_with_exc_handler(
            url=f"{settings.sms_manager_base_url}/route/{message_type}/{user_id}",
            method="get",
            headers={
                "Authorization": "Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJFZEt5cVRNYnEwbmlHY0hjejZyODNUTkJTVWJFcDE4ZGFrVWFLdGI3UmxNIn0.eyJleHAiOjE3NjI3NjkxMTEsImlhdCI6MTczMTMxOTUxMSwianRpIjoiMjEzOTYyZDgtMGY1Ni00NDk4LWI0MzUtN2Y5YmNhNmQ5MjZkIiwiaXNzIjoiaHR0cDovL2xvY2FsaG9zdDo4MDgwL3JlYWxtcy9ub3RpZmljYXRpb25fc2VydmVyIiwiYXVkIjoiYWNjb3VudCIsInN1YiI6ImY4NDU2MGIwLTZiNWMtNGNhOS1iYWE0LTNmOTA4NGY3N2U3MSIsInR5cCI6IkJlYXJlciIsImF6cCI6Im5vdGlmaWNhdGlvbl9zZXJ2ZXIiLCJzZXNzaW9uX3N0YXRlIjoiNjE2NWE3ZjUtMDUyMi00NzEzLWExN2EtZjRiMjBjY2YyODFjIiwiYWNyIjoiMSIsImFsbG93ZWQtb3JpZ2lucyI6WyIvKiJdLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsib2ZmbGluZV9hY2Nlc3MiLCJ1bWFfYXV0aG9yaXphdGlvbiIsImRlZmF1bHQtcm9sZXMtbm90aWZpY2F0aW9uX3NlcnZlciJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImFjY291bnQiOnsicm9sZXMiOlsibWFuYWdlLWFjY291bnQiLCJtYW5hZ2UtYWNjb3VudC1saW5rcyIsInZpZXctcHJvZmlsZSJdfX0sInNjb3BlIjoicHJvZmlsZSBlbWFpbCBVc2VySWQiLCJzaWQiOiI2MTY1YTdmNS0wNTIyLTQ3MTMtYTE3YS1mNGIyMGNjZjI4MWMiLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2UsInByZWZlcnJlZF91c2VybmFtZSI6IjgzZmVjMmEzLWEwZDctNGI3Zi05YzBmLWNhZWFkNzQyNWRhYiIsImlkIjoiODNmZWMyYTMtYTBkNy00YjdmLTljMGYtY2FlYWQ3NDI1ZGFiIn0.FD_NqWab9YQFSP2JMak3xY4gduYTnonkaj5htweKbmFA9oAvM_p8evwckf12sOTz4ofSS3Cjc6_UaWE1KMSf1bYPsUH4pbGpPMBmM6DLPB9anwr1WiDQIEAAlcLReREEzUG8LGAjqM7dn6mKn8DkWx6cDcU86gApHjveGAPKJo7h2M-tMga19zGBKyRD6QRzcCM03umgCWqJweujUC_g9QuwYEfbZsHwQ2l5eOQYrn4ErqWEhgqx2proHwneuAIcEG4Cx0s_nM3nXJF36ziKNove1gNdJ_8bvXzW0FHted7MZiYktWx7lnNXbYqu00KO5WfwuPPdSzk2tZJ1ECMsAg"  # noqa
            },
        )
        return response.json()

    def sms_task(self, obj_data: dict):
        recipients = obj_data.get("recipients")
        routes = self.get_routes(obj_data.get("type"), obj_data.get("user_id"))
        for batch in load_in_batches(data=recipients, size=SMS_DISPATCH_BATCH_SIZE):
            self.create_sms_network_queue(obj_data, batch, routes)
        return None

    def create_sms_network_queue(self, obj_data: dict, batch: list, routes: dict):
        for network in routes:
            network_recipients, other_recipients = self.filter_recipients(
                recipients=batch,
                prefix=routes.get(network, {}).get("prefix", []),
                odoo=obj_data.get("odoo_format"),
            )
            if network_recipients:
                self.create_route_task(
                    queue=f"{obj_data.get('queue_name')}_{network}",
                    obj_data=obj_data,
                    recipients=network_recipients,
                    routes=routes.get(network, {}).get("routes", []),
                )
            batch = other_recipients
        if batch:
            self.create_route_task(
                queue=f"{obj_data.get('queue_name')}_mtn",
                obj_data=obj_data,
                recipients=batch,
                routes=routes.get("mtn", {}).get("routes", []),
            )
        return None

    # noinspection PyMethodMayBeStatic
    def create_route_task(
        self, queue: str, obj_data: dict, recipients: list, routes: list
    ):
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
                    "odoo_format": obj_data.get("odoo_format"),
                    "user_id": obj_data.get("user_id"),
                    "task_id": obj_data.get("task_id"),
                    "origin": queue,
                    "routes": routes,
                },
            )
        except AppException.InternalServerException:
            publish_to_kafka(
                topic=obj_data.get("origin"),
                value={
                    "sms_id": obj_data.get("sms_id"),
                    "sender": obj_data.get("sender"),
                    "recipients": recipients,
                    "message": obj_data.get("message"),
                    "type": obj_data.get("type"),
                    "priority": obj_data.get("priority"),
                    "webhook_url": obj_data.get("webhook_url"),
                    "odoo_format": obj_data.get("odoo_format"),
                    "user_id": obj_data.get("user_id"),
                    "task_id": obj_data.get("task_id"),
                    "origin": obj_data.get("origin"),
                    "queue_name": obj_data.get("queue_name"),
                },
            )
        return None

    # noinspection PyMethodMayBeStatic
    def filter_recipients(self, recipients: list, prefix: list, odoo: bool = False):
        if odoo:
            return self.odoo_recipients(recipients, prefix)
        return self.other_recipients(recipients, prefix)

    # noinspection PyMethodMayBeStatic
    def odoo_recipients(self, recipients: list, prefix: list):
        numbers = []
        for recipient in recipients:
            number = recipient.get("number")
            if f"0{number[4:6]}" in prefix:
                numbers.append(recipient)
        difference = list_of_dict_to_set(recipients) - list_of_dict_to_set(numbers)
        return numbers, set_to_list_of_dict(difference)

    # noinspection PyMethodMayBeStatic
    def other_recipients(self, recipients: list, prefix: list):
        numbers = set()
        for recipient in recipients:
            if f"0{recipient[4:6]}" in prefix:
                numbers.add(recipient)
        return list(numbers), list(set(recipients) - numbers)
