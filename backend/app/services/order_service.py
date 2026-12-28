import uuid
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.razorpay import (
    RazorpayRequestError,
    create_razorpay_order,
    is_razorpay_configured,
    verify_payment_signature,
)
from app.models.order import Order, OrderItem
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import (
    OrderCreate,
    OrderCreateResponse,
    PaymentVerifyRequest,
)


class VariantNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class OrderNotFoundError(Exception):
    pass


class PaymentNotConfiguredError(Exception):
    pass


class PaymentGatewayError(Exception):
    pass


class InvalidPaymentSignatureError(Exception):
    pass


class OrderService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.order_repository = OrderRepository(session)
        self.product_repository = ProductRepository(session)

    async def create_order(
        self, payload: OrderCreate, user_id: uuid.UUID
    ) -> OrderCreateResponse:
        if not is_razorpay_configured():
            raise PaymentNotConfiguredError

        quantities: dict[uuid.UUID, int] = defaultdict(int)
        for item in payload.items:
            quantities[item.variant_id] += item.quantity

        variants = await self.product_repository.get_variants_by_ids(
            list(quantities)
        )
        variants_by_id = {variant.id: variant for variant in variants}

        for variant_id, quantity in quantities.items():
            variant = variants_by_id.get(variant_id)
            if variant is None or not variant.product.is_active:
                raise VariantNotFoundError
            if variant.stock < quantity:
                raise InsufficientStockError

        order = Order(
            user_id=user_id,
            customer_name=payload.customer_name.strip(),
            customer_email=payload.customer_email.lower(),
            customer_phone=payload.customer_phone.strip(),
            shipping_address=payload.shipping_address.strip(),
            status="pending",
            subtotal_paise=0,
            shipping_paise=0,
            total_paise=0,
        )

        subtotal_paise = 0
        for variant_id, quantity in quantities.items():
            variant = variants_by_id[variant_id]
            subtotal_paise += variant.price_paise * quantity
            order.items.append(
                OrderItem(
                    variant_id=variant.id,
                    product_name=variant.product.name,
                    brand_name=variant.product.brand.name,
                    size_ml=variant.size_ml,
                    unit_price_paise=variant.price_paise,
                    quantity=quantity,
                )
            )

        order.subtotal_paise = subtotal_paise
        order.total_paise = subtotal_paise + order.shipping_paise

        await self.order_repository.create(order)

        try:
            razorpay_order_id = await create_razorpay_order(
                amount_paise=order.total_paise,
                receipt=str(order.id),
            )
        except RazorpayRequestError as exc:
            await self.session.rollback()
            raise PaymentGatewayError(exc.reason) from None

        order.razorpay_order_id = razorpay_order_id
        await self.session.commit()

        return OrderCreateResponse(
            order_id=order.id,
            razorpay_order_id=razorpay_order_id,
            razorpay_key_id=settings.razorpay_key_id,
            amount_paise=order.total_paise,
            currency="INR",
        )

    async def verify_payment(
        self, payload: PaymentVerifyRequest, user_id: uuid.UUID
    ) -> Order:
        if not is_razorpay_configured():
            raise PaymentNotConfiguredError

        order = await self.order_repository.get_by_razorpay_order_id(
            payload.razorpay_order_id, for_update=True
        )
        if order is None or order.user_id != user_id:
            raise OrderNotFoundError
        if order.status == "paid":
            return order

        if not verify_payment_signature(
            payload.razorpay_order_id,
            payload.razorpay_payment_id,
            payload.razorpay_signature,
        ):
            raise InvalidPaymentSignatureError

        for item in order.items:
            decremented = await self.order_repository.decrement_stock(
                item.variant_id, item.quantity
            )
            if not decremented:
                await self.session.rollback()
                raise InsufficientStockError

        order.status = "paid"
        order.razorpay_payment_id = payload.razorpay_payment_id
        await self.session.commit()
        return order

    async def list_orders(self, user_id: uuid.UUID) -> list[Order]:
        return await self.order_repository.list_for_user(user_id)

    async def get_order(
        self, order_id: uuid.UUID, user_id: uuid.UUID
    ) -> Order | None:
        return await self.order_repository.get_for_user(order_id, user_id)