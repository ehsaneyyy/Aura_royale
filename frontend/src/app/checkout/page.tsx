import type { Metadata } from "next";

import { CheckoutView } from "@/features/cart/components/checkout-view";

export const metadata: Metadata = {
  title: "Checkout | Aura Royale",
};

export default function CheckoutPage() {
  return <CheckoutView />;
}
