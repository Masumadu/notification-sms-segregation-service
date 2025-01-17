from unittest import mock

import pytest

from app.api.api_v1.endpoints import prefix_base_url
from tests.base_test_case import BaseTestCase


@mock.patch("quantum_notify_auth.inter_service_request.DataRequest.http_request")
@mock.patch("app.KafkaPublisher")
class TestNetworkPrefixView(BaseTestCase):
    @pytest.mark.view
    def test_add_prefix(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.network_prefix_model.created_by)
            )
            response = test_client.post(
                f"{prefix_base_url}",
                headers=self.headers,
                json=self.network_prefix_test_data.add_prefix,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 201
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_get_all_prefix(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.network_prefix_model.created_by)
            )
            response = test_client.get(f"{prefix_base_url}", headers=self.headers)
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_update_prefix(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.network_prefix_model.created_by)
            )
            response = test_client.patch(
                f"{prefix_base_url}/{self.network_prefix_model.id}",
                headers=self.headers,
                json=self.network_prefix_test_data.update_prefix,
            )
        response_data = response.json()
        assert response_data
        assert response.status_code == 200
        assert isinstance(response_data, dict)

    @pytest.mark.view
    def test_delete_prefix(self, mock_kafka, mock_service_request, test_app):
        with test_app as test_client:
            mock_service_request.return_value = self.user_service_find_user(
                user_id=str(self.network_prefix_model.created_by)
            )
            response = test_client.delete(
                f"{prefix_base_url}/{self.network_prefix_model.id}",
                headers=self.headers,
            )
        assert response.status_code == 204
        assert response.content == b""
