import pytest

from tests.base_test_case import BaseTestCase


class TestRouteController(BaseTestCase):
    @pytest.mark.controller
    def test_sms_task(self, test_app):
        result = self.route_controller.sms_batch(
            obj_data=self.route_test_data.sms_batch()
        )
        assert result is None

    @pytest.mark.controller
    def test_sms_task_no_prefix(self, test_app):
        result = self.route_controller.sms_task(
            obj_data=self.route_test_data.sms_task(recipient=["+23320345565"])
        )
        assert result is None

    @pytest.mark.controller
    def test_sms_task_odoo_recipients(self, test_app):
        result = self.route_controller.sms_task(
            obj_data=self.route_test_data.sms_task(
                recipient=[{"number": "+23320345565"}], odoo=True
            )
        )
        assert result is None
