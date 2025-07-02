from unittest import mock

import pytest

from tests.base_test_case import BaseTestCase


class TestSegregationController(BaseTestCase):
    @pytest.mark.controller
    def test_sms_batch(self, test_app):
        result = self.route_controller.sms_batch(
            obj_data=self.route_test_data.sms_batch(), metadata={}
        )
        assert result is None

    @pytest.mark.controller
    def test_sms_batch_high_priority(self, test_app):
        result = self.route_controller.sms_batch(
            obj_data=self.route_test_data.sms_batch(priority="high_priority"),
            metadata={},
        )
        assert result is None

    @pytest.mark.controller
    def test_sms_batch_no_prefix(self, test_app):
        result = self.route_controller.sms_batch(
            obj_data=self.route_test_data.sms_batch(recipient=["+23320345565"]),
            metadata={},
        )
        assert result is None

    @pytest.mark.controller
    def test_sms_batch_odoo_recipients(self, test_app):
        result = self.route_controller.sms_batch(
            obj_data=self.route_test_data.sms_batch(
                recipient=[{"number": "+23320345565"}], odoo=True
            ),
            metadata={},
        )
        assert result is None

    @pytest.mark.controller
    def test_sms_batch_rabbit_exception(self, test_app):
        with mock.patch("app.tasks.publish_to_rabbitmq") as mock_rabbit:
            mock_rabbit.side_effect = self.mock_rabbit_exception
            result = self.route_controller.sms_batch(
                obj_data=self.route_test_data.sms_batch(
                    recipient=[{"number": "+23320345565"}], odoo=True
                ),
                metadata={},
            )
        assert result is None

    @pytest.mark.controller
    def test_sms_batch_celery_exception(self, test_app):
        with mock.patch("app.tasks.sms_task.celery.send_task") as celery_send:
            celery_send.side_effect = self.mock_celery_exception
            result = self.route_controller.sms_batch(
                obj_data=self.route_test_data.sms_batch(), metadata={}
            )
        assert result is None
