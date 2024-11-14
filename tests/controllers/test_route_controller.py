from unittest import mock

import pytest

from tests.base_test_case import BaseTestCase


class TestRouteController(BaseTestCase):
    @pytest.mark.controller
    def test_sms_task(self, test_app):
        with mock.patch(
            "app.controllers.v1.route_controller.http_request_with_exc_handler"
        ) as mock_service:
            mock_service.return_value = self.sms_manager_message_routes()
            result = self.route_controller.sms_task(
                obj_data=self.route_test_data.sms_task()
            )
        assert result is None

    @pytest.mark.controller
    def test_sms_task_no_prefix(self, test_app):
        with mock.patch(
            "app.controllers.v1.route_controller.http_request_with_exc_handler"
        ) as mock_service:
            mock_service.return_value = self.sms_manager_message_routes()
            result = self.route_controller.sms_task(
                obj_data=self.route_test_data.sms_task(recipient=["+23320345565"])
            )
        assert result is None

    @pytest.mark.controller
    def test_sms_task_odoo_recipients(self, test_app):
        with mock.patch(
            "app.controllers.v1.route_controller.http_request_with_exc_handler"
        ) as mock_service:
            mock_service.return_value = self.sms_manager_message_routes()
            result = self.route_controller.sms_task(
                obj_data=self.route_test_data.sms_task(
                    recipient=[{"number": "+23320345565"}], odoo=True
                )
            )
        assert result is None
