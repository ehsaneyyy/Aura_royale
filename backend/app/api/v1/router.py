from fastapi import APIRouter

from app.api.v1.routes.auth import auth_router
from app.api.v1.routes.order import order_router
from app.api.v1.routes.product import product_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(product_router)
api_router.include_router(order_router)
