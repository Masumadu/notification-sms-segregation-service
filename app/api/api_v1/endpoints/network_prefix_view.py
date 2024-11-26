import uuid

import pinject
from fastapi import APIRouter, Depends, Request, status
from fastapi_pagination import Page, Params
from quantum_notify_auth import AuthorizeRequest

from app.controllers.v1 import NetworkPrefixController
from app.repositories import NetworkPrefixRepository
from app.schema.v1 import (
    AddNetworkPrefixSchema,
    NetworkPrefixSchema,
    QueryNetworkPrefixSchema,
    UpdateNetworkPrefixSchema,
)

prefix_router = APIRouter()
prefix_base_url = "/sms/api/v1/network/prefix"

obj_graph = pinject.new_object_graph(
    modules=None,
    classes=[NetworkPrefixController, NetworkPrefixRepository],
)
network_prefix_controller: NetworkPrefixController = obj_graph.provide(
    NetworkPrefixController
)


@prefix_router.post(
    "",
    response_model=NetworkPrefixSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(AuthorizeRequest())],
)
def add_prefix(payload: AddNetworkPrefixSchema, request: Request):
    return network_prefix_controller.add_prefix(
        auth_user=request.state.auth_user, obj_data=payload.model_dump()
    )


@prefix_router.get(
    "",
    response_model=Page[NetworkPrefixSchema],
    dependencies=[Depends(AuthorizeRequest())],
)
def get_all_prefix(
    query_params: QueryNetworkPrefixSchema = Depends(),  # noqa
    pagination: Params = Depends(),  # noqa
):
    return network_prefix_controller.get_all_prefix(
        page_params=pagination,
        query_params=query_params.model_dump(),
    )


@prefix_router.patch(
    "/{prefix_id}",
    response_model=NetworkPrefixSchema,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(AuthorizeRequest())],
)
def update_prefix(
    prefix_id: uuid.UUID, payload: UpdateNetworkPrefixSchema, request: Request
):
    return network_prefix_controller.update_prefix(
        auth_user=request.state.auth_user,
        obj_id=str(prefix_id),
        obj_data=payload.model_dump(),
    )


@prefix_router.delete(
    "/{prefix_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(AuthorizeRequest())],
)
def delete_prefix(prefix_id: uuid.UUID, request: Request):
    return network_prefix_controller.delete_prefix(
        auth_user=request.state.auth_user, obj_id=str(prefix_id)
    )
