import os

import pytest
from fastapi.testclient import TestClient
from quantum_notify_auth import constants

from app.controllers.v1 import NetworkPrefixController, SegregationController
from app.core.database import Base, engine, get_db_session
from app.models import NetworkPrefixModel
from app.repositories import NetworkPrefixRepository
from tests.data import NetworkPrefixTestData, RouteTestData
from tests.utils import MockSideEffects


@pytest.mark.usefixtures("app")
class BaseTestCase(MockSideEffects):
    @pytest.fixture
    def test_app(self, app, mocker):
        app_env = os.getenv("APP_ENV")
        assert app_env == constants.TESTING_ENVIRONMENT, "set APP_ENV=testing"
        self.access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"  # noqa: E501
        self.refresh_token = self.access_token
        self.headers = {"Authorization": f"Bearer {self.access_token}"}
        Base.metadata.drop_all(bind=engine)
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes()
        yield test_client
        Base.metadata.drop_all(bind=engine)

    def setup_test_data(self):
        Base.metadata.create_all(bind=engine)
        self.route_test_data = RouteTestData()
        self.network_prefix_test_data = NetworkPrefixTestData()
        self.network_prefix_test_data = NetworkPrefixTestData()
        self.network_prefix_model = NetworkPrefixModel(
            **self.network_prefix_test_data.existing_prefix
        )
        self.commit_data_model(self.network_prefix_model)

    def commit_data_model(self, model):
        with get_db_session() as db_session:
            db_session.add(model)
            db_session.commit()
            db_session.refresh(model)

    def instantiate_classes(self):
        self.network_prefix_repository = NetworkPrefixRepository()
        self.network_prefix_controller = NetworkPrefixController(
            network_prefix_repository=self.network_prefix_repository
        )
        self.route_controller = SegregationController()

    def setup_patches(self, mocker, **kwargs):
        self.jwt_decode = mocker.patch(
            "quantum_notify_auth.utils.util.jwt.decode",
            return_value=self.mock_decode_token(
                str(self.network_prefix_model.created_by)
            ),
        )
        mocker.patch("quantum_notify_auth.log.MailHandler.send_mail")
        mocker.patch(
            "app.controllers.v1.segregation_controller.KafkaPublisher.publish_to_kafka"
        )
        mocker.patch("app.tasks.sms_task.celery")
