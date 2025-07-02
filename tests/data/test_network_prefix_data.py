from quantum_notify_auth.constants import SmsProviderEnum


class NetworkPrefixTestData:
    @property
    def existing_prefix(self):
        return {
            "name": SmsProviderEnum.telecel.value,
            "prefix": "050",
            "created_by": "e1185a35-b1b2-4f42-8a4c-5876d3965e88",
            "updated_by": "e1185a35-b1b2-4f42-8a4c-5876d3965e88",
        }

    @property
    def add_prefix(self):
        return {"name": SmsProviderEnum.telecel.value, "prefix": "020"}

    @property
    def update_prefix(self):
        return {"name": SmsProviderEnum.mtn.value, "is_active": True}
