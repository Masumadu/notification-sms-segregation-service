import os

import fakeredis
import pytest
from fastapi.testclient import TestClient

from app import constants
from app.controllers.v1 import RouteController
from tests.data import RouteTestData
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
        test_client = TestClient(app)
        self.setup_test_data()
        self.setup_patches(mocker)
        self.instantiate_classes(redis_instance=self.redis)
        yield test_client

    def setup_test_data(self):
        self.route_test_data = RouteTestData()

    def instantiate_classes(self, redis_instance):
        self.route_controller = RouteController(redis_service=redis_instance)

    def setup_patches(self, mocker, **kwargs):
        self.redis = mocker.patch(
            "app.services.redis_service.redis_conn",
            fakeredis.FakeStrictRedis(decode_responses=True),
        )
        mocker.patch("app.core.log.MailHandler.send_mail")
        mocker.patch("app.controllers.v1.route_controller.publish_to_kafka")
        mocker.patch("app.tasks.sms_task.celery")
