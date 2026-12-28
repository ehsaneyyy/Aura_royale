export type OrderItem = {
  variant_id: string;
  product_name: string;
  brand_name: string;
  size_ml: number;
  unit_price_paise: number;
  quantity: number;
};

export type OrderItemRequest = {
  variant_id: string;
  quantity: number;
};

export type OrderCreateRequest = {
  customer_name: string;
  customer_email: string;
  customer_phone: string;
  shipping_address: string;
  items: OrderItemRequest[];
};

export type OrderCreateResponse = {
  order_id: string;
  razorpay_order_id: string;
  razorpay_key_id: string;
  amount_paise: number;
  currency: string;
};

export type PaymentVerifyRequest = {
  razorpay_order_id: string;
  razorpay_payment_id: string;
  razorpay_signature: string;
};

export type Order = {
  id: string;
  user_id: string | null;
  customer_name: string;
  customer_email: string;
  customer_phone: string;
  shipping_address: string;
  status: string;
  subtotal_paise: number;
  shipping_paise: number;
  total_paise: number;
  razorpay_order_id: string | null;
  razorpay_payment_id: string | null;
  created_at: string;
  items: OrderItem[];
};
