from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate

from app.repositories import NetworkPrefixRepository
from app.utils import remove_none_fields


class NetworkPrefixController:
    def __init__(self, network_prefix_repository: NetworkPrefixRepository):
        self.network_prefix_repository = network_prefix_repository

    def add_prefix(self, auth_user: dict, obj_data: dict) -> dict:
        return self.network_prefix_repository.create(
            obj_in={
                "user_id": auth_user.get("id"),
                "name": obj_data.get("name"),
                "prefix": obj_data.get("prefix"),
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )

    def get_all_prefix(self, page_params: Params, query_params: dict) -> paginate:
        return self.network_prefix_repository.advance_query(
            keyword=query_params.get("keyword"),
            sort_param={
                "order": query_params.get("sort_order"),
                "column": query_params.get("sort_by"),
            },
            paginate_data=True,
            page_params=page_params,
        )

    def update_prefix(self, auth_user: dict, obj_id: str, obj_data: dict) -> dict:
        if obj_data.get("is_active"):
            obj_data["is_deleted"] = False
        return self.network_prefix_repository.update_by_id(
            obj_id=obj_id, obj_in=remove_none_fields(obj_data)
        )

    def delete_prefix(self, auth_user: dict, obj_id: str) -> None:
        self.network_prefix_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "is_active": False,
                "is_deleted": True,
                "deleted_at": datetime.utcnow(),
                "deleted_by": auth_user.get("id"),
            },
        )
        return None
