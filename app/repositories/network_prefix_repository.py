from app.core.repository import SQLBaseRepository
from app.models import NetworkPrefixModel


class NetworkPrefixRepository(SQLBaseRepository):
    model = NetworkPrefixModel
    object_name = "network prefix"
