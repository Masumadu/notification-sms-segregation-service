from fastapi import FastAPI

from .endpoints import prefix_base_url, prefix_router


def init_api_v1(app: FastAPI):
    app.include_router(
        router=prefix_router, tags=["Network Codes"], prefix=prefix_base_url
    )
