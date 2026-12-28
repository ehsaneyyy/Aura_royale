import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import (
    CurrentUserDependency,
    SessionDependency,
)
from app.schemas.order import (
    OrderCreate,
    OrderCreateResponse,
    OrderRead,
    PaymentVerifyRequest,
)
from app.services.order_service import (
    InsufficientStockError,
    InvalidPaymentSignatureError,
    OrderNotFoundError,
    OrderService,
    PaymentGatewayError,
    PaymentNotConfiguredError,
    VariantNotFoundError,
)

order_router = APIRouter(prefix="/order", tags=["order"])


@order_router.post(
    "", response_model=OrderCreateResponse, status_code=status.HTTP_201_CREATED
)
async def create_order(
    payload: OrderCreate,
    session: SessionDependency,
    current_user: CurrentUserDependency,
) -> OrderCreateResponse:
    try:
        return await OrderService(session).create_order(payload, current_user.id)
    except PaymentNotConfiguredError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payments are not configured",
        ) from None
    except VariantNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more products are unavailable",
        ) from None
    except InsufficientStockError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Insufficient stock for one or more items",
        ) from None
    except PaymentGatewayError as exc:
        gateway_messages = {
            "authentication_failed": (
                "Payment gateway authentication failed. Check Razorpay API keys."
            ),
            "invalid_request": "Payment gateway rejected the order request.",
            "network_error": "Payment gateway is unreachable. Please try again.",
            "invalid_response": "Payment gateway returned an invalid response.",
            "upstream_error": (
                "Payment gateway is temporarily unavailable. Please try again."
            ),
        }
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=gateway_messages.get(str(exc), "Payment gateway error"),
        ) from None


@order_router.post("/verify", response_model=OrderRead)
async def verify_payment(
    payload: PaymentVerifyRequest,
    session: SessionDependency,
    current_user: CurrentUserDependency,
) -> OrderRead:
    try:
        order = await OrderService(session).verify_payment(payload, current_user.id)
    except PaymentNotConfiguredError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payments are not configured",
        ) from None
    except OrderNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        ) from None
    except InvalidPaymentSignatureError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment signature",
        ) from None
    except InsufficientStockError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Insufficient stock for one or more items",
        ) from None
    return OrderRead.model_validate(order)


@order_router.get("", response_model=list[OrderRead])
async def list_orders(
    session: SessionDependency, current_user: CurrentUserDependency
) -> list[OrderRead]:
    orders = await OrderService(session).list_orders(current_user.id)
    return [OrderRead.model_validate(order) for order in orders]


@order_router.get("/{order_id}", response_model=OrderRead)
async def get_order(
    order_id: uuid.UUID,
    session: SessionDependency,
    current_user: CurrentUserDependency,
) -> OrderRead:
    order = await OrderService(session).get_order(order_id, current_user.id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return OrderRead.model_validate(order)