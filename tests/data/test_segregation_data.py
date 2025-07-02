class RouteTestData:
    def sms_batch(
        self,
        recipient: list = ["233505505050"],  # noqa
        odoo: bool = False,
        priority: str = "low_priority",
    ):  # noqa
        return {
            "sms_id": "83fec2a3-a0d7-4b7f-9c0f-caead7425dab",
            "sender": "testing",
            "recipients": recipient,
            "message": "testing",
            "priority": priority,
            "webhook_url": "http://localhost",
            "odoo_format": odoo,
            "user_id": "5a149429-961f-4a20-8234-05dc25b30ecd",
            "batch_id": "5a149429-961f-4a20-8234-05dc25b30ecd",
            "origin": "sms_request",
            "queue_name": "test_queue",
        }
