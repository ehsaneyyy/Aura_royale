import hashlib
import hmac
import logging

import httpx

from app.core.config import settings

RAZORPAY_ORDERS_URL = "https://api.razorpay.com/v1/orders"
logger = logging.getLogger(__name__)


class RazorpayNotConfiguredError(Exception):
    pass


class RazorpayRequestError(Exception):
    pass


def is_razorpay_configured() -> bool:
    return bool(settings.razorpay_key_id and settings.razorpay_key_secret)


async def create_razorpay_order(amount_paise: int, receipt: str) -> str:
    if not is_razorpay_configured():
        raise RazorpayNotConfiguredError

    payload = {"amount": amount_paise, "currency": "INR", "receipt": receipt}
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                RAZORPAY_ORDERS_URL,
                auth=(settings.razorpay_key_id, settings.razorpay_key_secret),
                json=payload,
            )
    except httpx.HTTPError as exc:
        logger.warning(
            "razorpay_order_request_failed error_type=%s message=%s",
            exc.__class__.__name__,
            str(exc)[:300],
        )
        raise RazorpayRequestError from exc

    if response.status_code >= 400:
        logger.warning(
            "razorpay_order_rejected status=%s body=%s",
            response.status_code,
            response.text[:500],
        )
        raise RazorpayRequestError

    try:
        data = response.json()
    except ValueError as exc:
        logger.warning("razorpay_order_invalid_json status=%s", response.status_code)
        raise RazorpayRequestError from exc

    order_id = data.get("id")
    if not isinstance(order_id, str):
        logger.warning("razorpay_order_missing_id status=%s", response.status_code)
        raise RazorpayRequestError
    return order_id


def verify_payment_signature(
    razorpay_order_id: str,
    razorpay_payment_id: str,
    signature: str,
) -> bool:
    message = f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    expected = hmac.new(
        settings.razorpay_key_secret.encode(),
        message,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
