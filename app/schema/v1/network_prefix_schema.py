import uuid
from datetime import datetime
from typing import Union

from fastapi import Query
from pydantic import BaseModel, Field
from quantum_notify_auth.constants import SmsProviderEnum, SortOrderEnum


class NetworkPrefixSchema(BaseModel):
    id: uuid.UUID
    name: str
    prefix: Union[str, None]
    country: Union[str, None]
    is_active: bool
    is_deleted: bool
    created_at: datetime
    created_by: Union[uuid.UUID, None]
    updated_at: datetime
    updated_by: Union[uuid.UUID, None]
    deleted_at: Union[datetime, None]
    deleted_by: Union[uuid.UUID, None]

    class Config:
        orm_mode = True


class AddNetworkPrefixSchema(BaseModel):
    name: SmsProviderEnum
    prefix: str = Field(min_length=3, max_length=3)

    class Config:
        use_enum_values = True


class UpdateNetworkPrefixSchema(BaseModel):
    name: SmsProviderEnum = None
    prefix: str = Field(default=None, min_length=3, max_length=3)
    is_active: bool = None

    class Config:
        use_enum_values = True


class QueryNetworkPrefixSchema(BaseModel):
    keyword: Union[str, None] = Query(None)
    sort_order: Union[SortOrderEnum, None] = Query(SortOrderEnum.desc)
    sort_by: Union[str, None] = Query("created_at")
