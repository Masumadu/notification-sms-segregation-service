import pytest

from app.models import NetworkPrefixModel
from tests.base_test_case import BaseTestCase, get_db_session


class TestNetworkPrefixModel(BaseTestCase):
    @pytest.mark.model
    def test_network_prefix_model(self, test_app):
        with get_db_session() as db_session:
            result = db_session.query(NetworkPrefixModel).get(
                self.network_prefix_model.id
            )
        assert result
        assert hasattr(result, "id")
        assert hasattr(result, "name")
        assert hasattr(result, "prefix")
        assert hasattr(result, "is_active")
        assert hasattr(result, "created_by")
        assert hasattr(result, "created_at")
        assert hasattr(result, "updated_by")
        assert hasattr(result, "updated_at")
        assert hasattr(result, "is_deleted")
        assert hasattr(result, "deleted_by")
        assert hasattr(result, "deleted_at")

    @pytest.mark.model
    def test_get_network(self, test_app):
        result = NetworkPrefixModel.get_network_prefix("050")

        assert result
        assert isinstance(result, NetworkPrefixModel)
