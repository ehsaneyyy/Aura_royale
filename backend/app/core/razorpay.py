import hashlib
import hmac

import httpx

from app.core.config import settings

RAZORPAY_ORDERS_URL= "https://api.razorpay.com/v1/orders"

class RazorpayNotConfiguredError(Exception):
    pass

class RazorpayRequestError(Exception):
    pass

def is_razorpay_configured() -> bool:
    return bool(settings.razorpay_key_id and settings.razorpay_key_secret)

async def create_razorpay_order(amount_paise:int,receipt:str) -> str:
    if not is_razorpay_configured():
        raise RazorpayNotConfiguredError
    payload={"amount":amount_paise,"currency":"INR","receipt":receipt}
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response=await client.post(
                RAZORPAY_ORDERS_URL,
                auth=(settings.razorpay_key_id,settings.razorpay_key_secret),
                json=payload,
    )
    except httpx.HTTPError as exc:
        raise RazorpayRequestError from exc
    if response.status_code >= 400:
        raise RazorpayRequestError
    data=response.json()
    order_id=data.get("id")
    if not isinstance(order_id,str):
        raise RazorpayRequestError
    return order_id

def verify_payment_signature(
        razorpay_order_id:str,razorpay_payment_id:str,signature:str) -> bool:
    message=f"{razorpay_order_id}|{razorpay_payment_id}".encode()
    expected=hmac.new(
        settings.razorpay_key_secret.encode(),message,hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,signature)