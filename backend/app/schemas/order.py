import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class OrderItemCreate(BaseModel):
    variant_id: uuid.UUID
    quantity: int = Field(ge=1, le=10)

class OrderCreate(BaseModel):
    customer_name:str=Field(min_length=2,max_length=120)
    customer_email: EmailStr
    customer_phone:str=Field(min_length=7,max_length=20)
    shipping_address:str=Field(min_length=10,max_length=500)
    items: list[OrderItemCreate]= Field(min_length=1,max_length=20)

class OrderItemRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id: uuid.UUID
    variant_id:uuid.UUID
    product_name:str
    brand_name:str
    size_ml:int
    unit_price_paise:int
    quantity:int

class OrderRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:uuid.UUID
    user_id:uuid.UUID | None
    customer_name:str
    customer_email:EmailStr
    customer_phone:str
    shipping_address: str
    status:str
    subtotal_paise:int
    shipping_paise:int
    total_paise:int
    razorpay_order_id:str | None
    razorpay_payment_id:str |None
    created_at: datetime
    items:list[OrderItemRead]

class OrderCreateResponse(BaseModel):
    order_id:uuid.UUID
    razorpay_order_id:str
    razorpay_key_id:str
    amount_paise:int
    currency:str="INR"

class PaymentVerifyRequest(BaseModel):
    razorpay_order_id:str=Field(min_length=1,max_length=120)
    razorpay_payment_id:str=Field(min_length=1,max_length=120)
    razorpay_signature:str=Field(min_length=1,max_length=256)
    