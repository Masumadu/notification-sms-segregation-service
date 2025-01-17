import pytest

from tests.base_test_case import BaseTestCase


class TestRouteController(BaseTestCase):
    @pytest.mark.controller
    def test_sms_batch(self, test_app):
        result = self.route_controller.sms_batch(
            obj_data=self.route_test_data.sms_batch(), metadata={}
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
