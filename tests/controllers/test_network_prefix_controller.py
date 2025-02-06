import uuid

import pytest
from fastapi_pagination import Page, Params
from quantum_notify_auth.exceptions import AppException

from app.models import NetworkPrefixModel
from tests.base_test_case import BaseTestCase


class TestNetworkPrefixController(BaseTestCase):
    @pytest.mark.controller
    def test_add_prefix(self, test_app):
        result = self.network_prefix_controller.add_prefix(
            auth_user=self.mock_decode_token(self.network_prefix_model.created_by),
            obj_data=self.network_prefix_test_data.add_prefix,
        )

        assert result
        assert isinstance(result, NetworkPrefixModel)

    @pytest.mark.controller
    def test_get_all_prefix(self, test_app):
        result = self.network_prefix_controller.get_all_prefix(
            query_params={},
            page_params=Params(),
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_delete_prefix(self, test_app):
        result = self.network_prefix_controller.delete_prefix(
            auth_user=self.mock_decode_token(self.network_prefix_model.created_by),
            obj_id=self.network_prefix_model.id,
        )
        assert result is None

    @pytest.mark.controller
    def test_delete_prefix_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.network_prefix_controller.delete_prefix(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_prefix(self, test_app):
        result = self.network_prefix_controller.update_prefix(
            auth_user=self.mock_decode_token(self.network_prefix_model.created_by),
            obj_id=self.network_prefix_model.id,
            obj_data=self.network_prefix_test_data.update_prefix,
        )
        assert result
        assert isinstance(result, NetworkPrefixModel)

    @pytest.mark.controller
    def test_update_prefix_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.network_prefix_controller.update_prefix(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
                obj_data=self.network_prefix_test_data.update_prefix,
            )
        assert not_found.value.status_code == 404
